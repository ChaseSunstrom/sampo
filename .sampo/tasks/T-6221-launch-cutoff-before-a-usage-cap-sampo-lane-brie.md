---
id: T-6221
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T06:06:23Z
updated: 2026-11-23T07:03:47Z
asked: derived
builder_model: haiku
base: 542a38fa71344ce1d874a5f78f51b6b4aae99ef4
base_tree: e50a7602e0dec86716165f17bc8576540facf56b
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-23T06:07:18Z
plan0_scope: []
builder_returned: 2026-11-23T06:10:20Z
pilot_for: 2026-11-23T06:10:20Z
review_tree: 0ebf6664e23e
pilot_tip: bc97b5d6ea83f4009c88d03133e06539d28d36cc
pilot_ok: [adversary:bc97b5d6ea83f4009c88d03133e06539d28d36cc, edge:bc97b5d6ea83f4009c88d03133e06539d28d36cc]
changes_asked: lane-pilot
changes_asked_at: 2026-11-23T06:10:47Z
changes_asked_tree: 0ebf6664e23e
pilot_done_for: 2026-11-23T06:10:20Z
pilot_done_tip: bc97b5d6ea83f4009c88d03133e06539d28d36cc
pilot_outcome: exception
lane_stop: merged 2026-11-23T07:02:37Z
ptier: small
ptier_why: claimed S
verified: strong
unproven: [meaning, perf-typed]
---
# Launch cutoff before a usage cap: sampo lane brief refuses a new lane (urgent and…
## Raw request
> Launch cutoff before a usage cap: sampo lane brief refuses a new lane (urgent and in-flight recoveries excepted) when sampo budget projects the weekly cap within the p90 brief-to-merge time plus a margin, and sampo next puts the in-flight lanes first, so no lane opened late is stranded mid-flight when usage runs out (the user, 2026-11-23)
## Interpretation
Reading 1 (chosen): the user wants no lane opened that cannot finish before the weekly usage cap cuts sessions off, because a lane cut mid-flight is stranded (uncommitted work, an unreviewed tip, a parked merge). So sampo lane brief refuses a brand-new lane, beside its land-backlog hold in builder_brief, when budget.pace() puts 100% weekly closer than the p90 brief-to-merge time plus a margin. Urgent tasks, recoveries and resumes (resume_branch set) still pass, because they are finishing work. --why REASON overrides it, as the backlog hold does. Reading 2: stop every Claude call near the cap. Ruled out: in-flight lanes must still get their review, fix rounds and land, so that they finish.
## Assumptions (confidence)
## Acceptance criteria
- [x] a brand-new lane is refused when the weekly cap is projected inside the p90 brief-to-merge time plus 30 min, naming the hours left and the p90; an urgent task, a recovery or resume, --why, an unknown rate, and a cap far away all still brief — verify with `python3 plugin/tests/run.py test_lanes -k UsageCutoff`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: budget.pace(week) already gives used and rate (weekly_rate), and builder_brief's land-backlog hold already has the refusal shape (urgent, resume and --why exceptions, the _batch_refusal wrapper, the 'leave planned' text). Add hours_left = (100 - used) / rate when the rate is known. Take the p90 brief-to-merge minutes of the last 20 landed lanes from data the brief already loads, falling back to 90 min, with a 30 min margin. Refuse when hours_left*60 < p90 + margin. Likely outcome: no new lane in the last ~2 h before the cap. Fails if the rate is unknown, so an unknown rate never holds, the same rule pace() uses. 2) A daemon that kills builders near the cap. Fails because a killed builder is exactly the stranded lane this task exists to stop. 3) Do less: a fixed rule of no briefs past 97%. Fails because the time left depends on the burn rate (1.8%/h tonight against 0.1%/h on a quiet day). Choice 1 (85%): one condition beside an existing hold, with no subprocess and no new state.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: UsageCutoff (refused near the cap; urgent, resume, --why, unknown rate, far cap pass) red on trunk
2. [x] lanes.py builder_brief: the cutoff hold beside the land-backlog hold; budget.py: hours_left(pace); p90 from the last 20 landed lanes (fallback 90 min); docs/map line; NUMBERS: brief time before and after
## Resume here
## Docs impact
none: no new module or rule; the cutoff is a hold beside the land-backlog hold
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k UsageCutoff` → ✗ exit 1 · Ran 8 tests in 6.1s (1 jobs, 16 at a time; slowest: UsageCutoff 1s; cpu 5.3 s) / FAILED (1 classes: test_lanes.UsageCutoff) [ran] [tree f3b4ff3f7850] [world c30dcdb9a4] (2026-11-23T06:08:43Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k UsageCutoff` → ✗ exit 1 · Ran 8 tests in 2.5s (1 jobs, 16 at a time; slowest: UsageCutoff 1s; cpu 1.8 s) / FAILED (1 classes: test_lanes.UsageCutoff) [ran] [tree f3b4ff3f7850] [world c30dcdb9a4] (2026-11-23T06:08:58Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k UsageCutoff` → exit 0 · Ran 8 tests in 3.2s (1 jobs, 16 at a time; slowest: UsageCutoff 1s; cpu 2.1 s) / OK [ran] [tree 0ebf6664e23e] [world c30dcdb9a4] (2026-11-23T06:09:10Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k UsageCutoff` → exit 0 · Ran 8 tests in 3.2s (1 jobs, 16 at a time; slowest: UsageCutoff 1s; cpu 2.1 s) / OK [ran] [tree 0ebf6664e23e] [world c30dcdb9a4] (2026-11-23T06:09:10Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k UsageCutoff` → exit 0 · Ran 8 tests in 2.3s (1 jobs, 16 at a time; slowest: UsageCutoff 1s; cpu 1.9 s) / OK [ran] [tree 0ebf6664e23e] [world c30dcdb9a4] (2026-11-23T06:10:10Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 0ebf6664e23e] (2026-11-23T06:11:19Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 0ebf6664e23e] (2026-11-23T06:11:20Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k UsageCutoff` → exit 0 · Ran 8 tests in 4.1s (1 jobs, 16 at a time; slowest: UsageCutoff 2s; cpu 1.9 s) / OK [ran] [tree 9662c6d1db03] [world c30dcdb9a4] (2026-11-23T07:03:28Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bc97b5d6e)` → as recorded before the merge, after lane tip bc97b5d6e [tree 9662c6d1db03] (2026-11-23T07:03:28Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bc97b5d6e)` → as recorded before the merge, after lane tip bc97b5d6e [tree 9662c6d1db03] (2026-11-23T07:03:28Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bc97b5d6e)` → as recorded before the merge, after lane tip bc97b5d6e [tree 9662c6d1db03] (2026-11-23T07:03:28Z)
## Log
- 2026-11-23T06:06:23Z created
- 2026-11-23T06:07:04Z set tier=S, type=PERFORMANCE
- 2026-11-23T06:07:08Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6221.builder.md
- 2026-11-23T06:07:18Z focused
- 2026-11-23T06:07:18Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-23T06:10:21Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T06:11:44Z lane pilot: changes needed: intent after 1 fix round (the fix session left a git-ignored file (plugin/lib/sampo/__pycache__/loop.cpython-314.pyc): never committed, but read by the review and the checks); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-23T07:02:37Z merged worktree-agent-aa4cab7fc5d75ff23 in merge train
- 2026-11-23T07:03:35Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T07:03:38Z done
- 2026-11-23T07:03:38Z land: close commit pending
- 2026-11-23T07:03:45Z committed 4b5df9925 (1 file)
- 2026-11-23T07:03:46Z land: close committed
- 2026-11-23T07:03:47Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aa4cab7fc5d75ff23
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6158 [FEATURE M, active, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)…
- T-5765 [FIX M, done, 2 steps] `sampo lane recover ID` refuses a lane the land parked for a merge conflict whose… — lesson: builder_proc names the launching session, whic…
- T-5736 [FEATURE M, planned, 3 steps] `sampo measure cpu-per-lane`: CPU core-minutes per merged lane each day, split by where…
- decision 2026-11-08: [costly] [confidence: 75%] Pace new subagents to the Wednesday 07:00 UTC horizon (budget set --until 2026-11-11T07:00Z): in-flight builders finish, …
- similar past tasks were M: consider --tier M
- the similar finished task took 2 steps
## Close fields
CHANGELOG: sampo lane brief holds a new lane when the weekly usage cap is projected within the p90 brief-to-merge time plus 30 min, so no lane is stranded mid-flight (T-6221)
TITLE: Launch cutoff before a usage cap: a new lane is held when the weekly cap lands inside its p90 brief-to-merge time (T-6221)
LESSON: a gate on starting new work must compare the time the work needs to finish with the time left, not only the load now
NUMBERS: none: a refusal gate on new briefs; brief time not measured before or after, the added cost is one 30-day ledger read per brief
DOCS: none: no new module or rule; the cutoff is a hold beside the land-backlog hold
LENSES: cost: one 30-day indexed ledger read per brief call × briefs; error: an unknown rate, no weekly reading or a ledger error passes (fails open, as pace() does); races: none, the gate reads no lock and writes nothing; test: `test_a_new_lane_near_the_cap_is_refused_with_the_hours_and_the_p90` fails without the change; input: task ids and the ledger task field are split on commas, no paths or shell text
## Measurements
none: a refusal gate on new briefs; brief time not measured before or after, the added cost is one 30-day ledger read per brief
## Lessons
- a gate on starting new work must compare the time the work needs to finish with the time left, not only the load now
## Plan gaps
- failed first: step 1 test-first: UsageCutoff (refused near the cap; urgent, resume, --why, unknown rate, far cap pass) r…
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/budget.py
- plugin/lib/sampo/lanes.py
