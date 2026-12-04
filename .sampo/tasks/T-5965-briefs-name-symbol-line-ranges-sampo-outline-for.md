---
id: T-5965
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: [T-5947]
source: discovered
created: 2026-11-22T19:58:10Z
updated: 2026-11-26T00:14:12Z
asked: derived
builder_model: local
builder_local: jarvis
base: 58b7404c42941215cfbd654860e6d1e539d4c5a8
base_tree: 7955bfdb578fd12ec06392fbabfbf888d69ad664
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-22T19:58:25Z
plan0_scope: []
resolves: [uncommitted@2026-11-22T20:31:08Z]
builder_returned: 2026-11-22T20:32:50Z
pilot_for: 2026-11-22T20:32:50Z
lane_stop: merged 2026-11-22T20:55:30Z
review_tree: 288c0b07697e
ptier: small
ptier_why: claimed S
verified: strong
unproven: [perf-typed]
---
# Briefs name symbol line ranges (sampo outline) for every file to read, so builders never open a 6-13k-line module whole
## Raw request
> Briefs name symbol line ranges (sampo outline) for every file to read, so builders never open a 6-13k-line module whole
## Interpretation
Part of the context task. cli.py 12,896 lines, core.py 10,633, lanes.py 8,447, train.py 6,442; a builder that reads one whole costs 100k+ tokens re-read every turn. Reading 1 (chosen): sampo lane brief resolves each named symbol or file in the brief's steps and scope to its outline line range and prints 'Read: path:start-end (symbol)'; the builder rules say read ranges, not whole files over 1,500 lines. Reading 2: split the modules; kept as a later CLEAN, it conflicts with every running lane.
## Assumptions (confidence)
## Acceptance criteria
- [x] a brief whose steps name lanes.pm_stuck_line prints its line range from the outline, and fm-builder.md says to read ranges for files over 1,500 lines — verify with `python3 plugin/tests/run.py test_lanes -k BriefRanges`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first over a fixture module; implement in the brief writer with sampo outline's index
## Resume here
## Docs impact
plugin/agents/fm-builder.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BriefRanges` → ✗ exit 1 · run.py: no test matches test_lanes with -k BriefRanges [ran] [tree 68409d29cc54] [world c30dcdb9a4] (2026-11-22T19:58:32Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BriefRanges` → ✗ exit 1 · run.py: no test matches test_lanes with -k BriefRanges [ran] [tree 68409d29cc54] [world c30dcdb9a4] (2026-11-22T20:28:40Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 288c0b07697e] (2026-11-26T00:00:40Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BriefRanges` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.6 s) / OK [ran] [tree 74c0852d2f3d] [world c30dcdb9a4] (2026-11-26T00:13:49Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k BriefRanges` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.6 s) / OK [ran] [tree 74c0852d2f3d] [world c30dcdb9a4] (2026-11-26T00:13:49Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9f835a93c)` → as recorded before the merge, after lane tip 9f835a93c [tree 74c0852d2f3d] (2026-11-26T00:13:49Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9f835a93c)` → as recorded before the merge, after lane tip 9f835a93c [tree 74c0852d2f3d] (2026-11-26T00:13:49Z)
## Log
- 2026-11-22T19:58:10Z created
- 2026-11-22T19:58:20Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5965.builder.md
- 2026-11-22T19:58:21Z lane: ~/.claude/foreman.lanes/T-5965 on foreman/T-5965
- 2026-11-22T19:58:21Z local builder started: sampo code on jarvis in ~/.claude/foreman.lanes/T-5965
- 2026-11-22T19:58:25Z focused
- 2026-11-22T19:58:25Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-22T20:28:40Z local builder stopped: sampo code ended 1
- 2026-11-22T20:31:18Z focused
- 2026-11-22T20:32:50Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-22T20:55:30Z merged foreman/T-5965 in merge train
- 2026-11-26T00:13:58Z done
- 2026-11-26T00:13:58Z land: close commit pending
- 2026-11-26T00:14:10Z committed 5813dbb30 (1 file)
- 2026-11-26T00:14:12Z land: close committed
- 2026-11-26T00:14:12Z lane removed: ~/.claude/foreman.lanes/T-5965
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5501 [CLEAN M, planned, 2 steps] The agents lose the old Foreman prefix: sampo:builder, sampo:reviewer, sampo:recon,…
- T-5962 [PERFORMANCE L, planned, 1 steps] Less context per turn for the lead and every subagent, and fewer compactions
- T-5736 [FEATURE M, planned, 3 steps] `sampo measure cpu-per-lane`: CPU core-minutes per merged lane each day, split by where…
- decision 2026-11-22: [costly] Parked T-5736 at a one-way, ambiguous step: Add the cpu_per_lane measure in measure.py from the run cache, close records, train ledger and …
## Measurements
none: no metric measured
## Lessons
- give the reader the range, not just the file: a brief that resolves names to lines saves the whole-file read.
