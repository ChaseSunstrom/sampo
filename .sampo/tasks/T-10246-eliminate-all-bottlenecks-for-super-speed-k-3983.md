---
id: T-10246
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T22:32:18Z
updated: 2026-12-03T18:55:25Z
asked: derived
trigger: discovered
group: recurring user feedback, no cause linked
---
# Eliminate all bottlenecks for super speed (K-398394, said 5x)
## Raw request
> eliminate all bottlenecks for super speed (K-398394, said 5x)
> CONTEXT: K-398394 reported again on 2026-12-02T06:29:02Z: said again and again within 7 days with no task linked; the earlier cause was wrong or incomplete
## Interpretation
Reading 1 (chosen): the user keeps asking to find and eliminate the bottlenecks, and each past answer fixed one named sink without ever giving a standing, measured ranking of where a lane's wall time goes, so the next steer starts from zero; the fix is a ranked bottleneck line derived from the ledger, in `sampo lane stats`, that names the slowest stage over recent landed lanes. Reading 2 (ruled out): one more point fix to a guessed sink (land queue, merge train, a hook), because T-10222, T-10240 and T-10248 already hold those guesses as separate captures and the recurrence note says the earlier cause was wrong or incomplete: a guess is what has failed; a measurement is what is missing. The run-time phase_summary (T-6434) prints once to a run log and is not kept, so it cannot answer across runs.
## Assumptions (confidence)
## Acceptance criteria
- [ ] lanes.bottleneck(p) returns, over lanes landed in the last 7 days, the lane count and per-stage median and total seconds from stage_times, plus the slowest stage by total, and None when no lane landed — verify with `python3 plugin/tests/run.py test_lane_flow -k Bottleneck`
- [ ] sampo lane stats prints one 'slowest stage: <stage> <minutes>' line after the 'Builder done to landed' line and the --json payload carries the same ranking under 'bottleneck' — verify with `python3 plugin/tests/run.py test_lane_flow -k Bottleneck && sampo lane stats | grep -q 'slowest stage'`
## Non-goals
## Approach (options → choice → why)
Option 1: persist phase_summary's per-lane phase seconds from serve.py to a new jsonl and read it in lane stats; likely outcome: a new writer that can drift from the real instants and only covers lanes run by `sampo run`, not hand-driven lanes. Option 2: use-what-exists: stage_times (lanes.py, T-5839) already derives each lane's built/reviewed/accepted/landed/closed gaps on read from ledger events, so aggregate it over landed lanes of the last 7 days (median and total minutes per stage) and print the slowest stage next to the existing 'Builder done to landed' line in `sampo lane stats`, with the same numbers in the --json payload; likely outcome: no new writer, works for every lane, small change in lanes.py plus tests. Option 3: do-less: just tell the user about `sampo lane stats` median; fails if: it still names no stage, so the recurring ask is not answered. Option 4: a full profiler across hooks, land gates and sessions; fails if: it is cross-cutting L work with no single verifiable done, and it duplicates T-10240 and T-10222. Choice 2 (75%): reuses the existing derive-on-read stage times, adds the missing ranking, and is verifiable by a unit test plus the live verb.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write failing tests first in plugin/tests/test_lane_flow.py (class Bottleneck): ledger fixtures with several landed lanes give per-stage median and total and name the slowest; a lane older than 7 days, an unlanded lane and an empty ledger are left out or give None; a lane with a missing stage never raises.  <- CURRENT
2. [ ] Add lanes.bottleneck(p) in plugin/lib/sampo/lanes.py: one stage_events read, stage_times for each lane landed in the window, aggregate gap_s per stage (median, total, count), pick the slowest by total; bounded by the existing STAGE_WINDOW.
3. [ ] Wire it into the `lane stats` action in lanes.py: one text line 'slowest stage: <stage> <minutes> of <lane count> lanes (median <m> min each)' under the landing lines, and the 'bottleneck' key in the json payload; leave the output unchanged when it is None.
4. [ ] Run the Bottleneck tests, the whole test_lane_flow and test_lanes modules, then sampo lane stats on the real ledger and read the line; capture the named top stage as a follow-up task with --source discovered.
5. [ ] Look at the real surface first (K-398394): open the real thing the user looks at (the merge status) and record what you see (sampo shot URL, curl); the earlier cause was wrong or incomplete, so find the cause there before changing anything
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lane_flow -k Bottleneck` → ✗ exit 1 · run.py: no test matches test_lane_flow with -k Bottleneck [ran] [world c30dcdb9a4] (2026-12-03T18:30:53Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_flow -k Bottleneck && sampo lane stats | grep -q 'slowest stage'` → ✗ exit 1 · run.py: no test matches test_lane_flow with -k Bottleneck [ran] [world c30dcdb9a4] (2026-12-03T18:30:53Z)
## Log
- 2026-12-02T22:32:18Z created
- 2026-12-03T18:55:25Z reported again on 2026-12-03T18:50:48Z (K-398394, said 6x: eliminate all bottlenecks for super speed) while open; the work goes on
## Follow-ups captured
