---
id: T-10240
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T22:31:40Z
updated: 2026-12-03T18:33:30Z
asked: derived
trigger: discovered
group: recurring user feedback, no cause linked
---
# Understanding why the land is slow (K-0B4173, said 3x)
## Raw request
> understanding why the land is slow (K-0B4173, said 3x)
> CONTEXT: K-0B4173 reported again on 2026-11-27T17:49:52Z: said again and again within 7 days with no task linked; the earlier cause was wrong or incomplete
## Interpretation
Reading 1 (chosen): the user asked three times (2026-11-27 04:46 and 17:49, plus a repeat) why landing and acceptance take so long; the earlier causes were wrong or incomplete, so the fix is a measured attribution of the accepted-to-landed time (the land stage: median 42 min, p90 3.0 h over 356 lanes in the last 7 days per sampo digest, up 13 min) into its causes, read from the lane ledger and the land log, then the largest cause fixed or filed with its number. Reading 2 (ruled out): speed up one specific step guessed from the log (the 900 s live-gate wall, the 1800 s repo-shape wall) now, because the same steers said 'the earlier cause was wrong', and the land log alone shows several candidates (gate 20-126 min per train, trains carrying 0 lanes that wait 40-60 min, repo-shape cuts, project-lock waits, batches of 47 lanes) with no ranking.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A land-time attribution exists and is tested on a fixture ledger and land log: it splits accepted-to-landed into causes, ranks them and names the top one — verify with `python3 plugin/tests/run.py test_land_why`
- [ ] sampo lane stats --land prints a 'Slowest land stage' line with the cause, its median and its share of the land time, and --json carries the same rows — verify with `python3 plugin/tests/run.py test_land_why.LaneStatsLand`
- [ ] The existing stats output is unchanged without the flag — verify with `python3 plugin/tests/run.py test_lanepilot_trigger -k test_report_lane_stats_prints_the_builder_done_to_landed_median`
## Non-goals
## Approach (options → choice → why)
Option 1: add `sampo lane stats --land`, a read-only breakdown beside the existing 'Builder done to landed' line in lanes.stats: for each lane landed in the last 7 days, split accepted-to-landed (ledger events accepted, lane_merge, and the train events the land writes) into queue wait, train wait, gate run, held or cut-and-retried trains, hand-close waits, and print each cause's median, p90 and share, naming the top one; likely outcome: the next steer gets a number instead of a guess, and the top cause becomes a task. Option 2: use-what-exists: read sampo digest stage medians and the land.log 'Train N: gate X min, waiting Y min' lines by hand and write the finding into a task; likely outcome: one-off answer that goes stale and the user asks a fourth time. Option 3: do-less: raise or lower SAMPO_SHAPE_BATCH_WALL_S and the 900 s live-gate wall; fails if the cut trains were never the biggest share, which the data does not yet say (119 live-gate wall hits and 4 shape-batch stops in the log, against trains of 0 lanes that still wait 40-60 min). Option 4: a new daily land-profile timer with its own ledger event; fails if it duplicates stage_times and landing() in lanes.py and the 'Train N' lines train.py already prints, adding a second place the numbers can drift (the repeat-concern rule says fix the existing mechanism, never a new one beside it). Choice 1 (75%): it extends stage_times/landing, which already hold the ledger reads, adds no timer, and gives the evidence a fix needs.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Look at the real surface first (K-0B4173): read the lane ledger (accepted, lane_merge, train events) and land.log for the last 7 days and record the measured split of accepted-to-landed time per cause (queue wait, train wait, gate run, cut or held trains, lock waits, empty trains) before changing code  <- CURRENT
2. [ ] Write the failing test plugin/tests/test_land_why.py with a fixture ledger and land log where one cause clearly dominates; add land_why(p) beside landing() in plugin/lib/sampo/lanes.py and the --land flag on sampo lane stats until it passes (bounded reads like STAGE_WINDOW, never raising)
3. [ ] Run it on the real project, put the measured split in the task log, and fix the top cause if it is small (S/M) or capture it as its own task with the number; if the top cause is a wall or knob already in train.py, say what the data shows before touching it
4. [ ] Docs: one line for the flag in the lane stats help text; run the affected tests and sampo check, then finish the task with the measured before-number in the audit
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_land_why` → ✗ exit 1 · run.py: no test matches test_land_why [ran] [world c30dcdb9a4] (2026-12-03T18:33:30Z)
- (ac 2) `python3 plugin/tests/run.py test_land_why.LaneStatsLand` → ✗ exit 1 · run.py: no test matches test_land_why.LaneStatsLand [ran] [world c30dcdb9a4] (2026-12-03T18:33:30Z)
## Log
- 2026-12-02T22:31:40Z created
## Follow-ups captured
