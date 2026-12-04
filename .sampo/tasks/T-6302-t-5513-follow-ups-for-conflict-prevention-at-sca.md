---
id: T-6302
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/lane_overlap.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/lane_preview.py]
depends_on: []
source: discovered
created: 2026-11-25T07:25:29Z
updated: 2026-12-01T00:26:12Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_lane_overlap.py -q, python3 -m pytest plugin/tests/test_lane_brief.py -q]
batched_in: T-8268
---
# T-5513 follow-ups for conflict prevention at scale: hot_files reads the new lane_stop files (no double count with lane_conflict); sampo lane brief T-N checks cross-lane overlap like --ready; a multi-id train's left-out lanes write lane_stop; clash_files keeps the structured file list, not a parse of the cut reason string
## Raw request
> T-5513 follow-ups for conflict prevention at scale: hot_files reads the new lane_stop files (no double count with lane_conflict); sampo lane brief T-N checks cross-lane overlap like --ready; a multi-id train's left-out lanes write lane_stop; clash_files keeps the structured file list, not a parse of the cut reason string
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a single-task brief warns on an open lane that edits the same files — verify with `python3 plugin/tests/run.py test_lanes -k BriefOneOverlap`
- [ ] hot_files counts lane_stop files once — verify with `python3 plugin/tests/run.py test_lanes -k HotFilesStop`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Read the lane_stop and lane_conflict writers and the hot_files reader in plugin/ to find where file counts come from.  <- CURRENT
2. [ ] Make hot_files read the lane_stop files and dedupe them against lane_conflict entries so each file is counted once.
3. [ ] Make the sampo lane brief T-N path run the same cross-lane overlap check that --ready uses, and warn on any open lane that edits the same files.
4. [ ] Make a multi-id train's left-out lanes write a lane_stop record.
5. [ ] Make clash_files take the structured file list from the lane_stop record instead of parsing the cut reason string.
6. [ ] Add the BriefOneOverlap and HotFilesStop tests to test_lanes and run both verify commands.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T07:25:29Z created
- 2026-11-27T14:14:35Z planning pass: wrote steps from one model call
- 2026-11-27T14:14:44Z planning pass: scope plugin/lib/sampo/lane_overlap.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/lane_preview.py
- 2026-11-29T23:24:55Z batched into T-8268
## Follow-ups captured
- [ ] CLEAN: CLEAN: lane_overlap.py HUB list is hard-coded (lines 27-28) and diverges from serve._hub; use one source. (f-4bd33c73 discovered)
