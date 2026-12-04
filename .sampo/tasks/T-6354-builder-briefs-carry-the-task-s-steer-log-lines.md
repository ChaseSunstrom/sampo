---
id: T-6354
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T09:26:56Z
updated: 2026-11-25T21:46:51Z
asked: derived
builder_model: haiku
base: d099baaada2237310b2d55a7d5b1870d56a6f2e7
base_tree: a06342c28d7909c7a1d6e576e19a545c67c91855
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T10:51:48Z
plan0_scope: []
pilot_for: 2026-11-25T12:34:23Z
pilot_done_for: 2026-11-25T12:34:23Z
pilot_done_tip: 669c33feecdd49dc6666ff4cd89c862450e354a1
pilot_outcome: accepted
resolves: [uncommitted@2026-11-25T10:56:27Z, uncommitted@2026-11-25T11:03:58Z]
resolve_causes: [no-commit]
resolve_reported: cap
recoveries: [uncommitted@2026-11-25T12:26:03Z]
builder_returned: 2026-11-25T12:34:23Z
review_tree: f01e9cd7e2a9
reviewed_tip: 669c33feecdd49dc6666ff4cd89c862450e354a1
ptier: small
ptier_why: claimed S
accepted_tip: 669c33feecdd49dc6666ff4cd89c862450e354a1
accepted_at: 1795610153.0
lane_stop: merged 2026-11-25T12:43:07Z
verified: strong
---
# Builder briefs carry the task's steer: log lines: a steer logged after planning (e.g. T-6331's 'one process per lane, not a thread') never reaches the builder, so the lead re-types it into the launch prompt by hand
## Raw request
> Builder briefs carry the task's steer: log lines: a steer logged after planning (e.g. T-6331's 'one process per lane, not a thread') never reaches the builder, so the lead re-types it into the launch prompt by hand
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a task with a 'steer: …' log line gets a '## Steers (newest wins over the steps)' section in its builder brief, newest first, capped to the brief budget — verify with `python3 plugin/tests/run.py test_lanes -k BriefCarriesSteers`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: BriefCarriesSteers red on trunk
2. [x] the builder brief writer copies the task's steer: log lines into a Steers section above the steps; resume briefs too
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BriefCarriesSteers` → ✗ exit 1 · run.py: no test matches test_lanes with -k BriefCarriesSteers [ran] [world c30dcdb9a4] (2026-11-25T09:48:05Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BriefCarriesSteers` → ✗ exit 1 · run.py: no test matches test_lanes with -k BriefCarriesSteers [ran] [world c30dcdb9a4] (2026-11-25T10:50:52Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BriefCarriesSteers` → ✗ exit 1 · Ran 3 tests in 5.8s (1 jobs, 16 at a time; slowest: BriefCarriesSteers 1s; cpu 5.4 s) / FAILED (1 classes: test_lanes.BriefCarriesSteers) [ran] [tree f19be9bc91fc] [world c30dcdb9a4] (2026-11-25T10:52:42Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BriefCarriesSteers` → exit 0 · Ran 3 tests in 6.0s (1 jobs, 16 at a time; slowest: BriefCarriesSteers 2s; cpu 5.1 s) / OK [ran] [tree 00bf656a11a3] [world c30dcdb9a4] (2026-11-25T12:32:34Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k BriefCarriesSteers` → exit 0 · Ran 3 tests in 6.0s (1 jobs, 16 at a time; slowest: BriefCarriesSteers 2s; cpu 5.1 s) / OK [ran] [tree 00bf656a11a3] [world c30dcdb9a4] (2026-11-25T12:32:34Z)
- `python3 plugin/tests/run.py test_lanes -k BriefCarriesSteers` → ✗ exit 1 · Ran 3 tests in 19.9s (1 jobs, 16 at a time; slowest: BriefCarriesSteers 2s; cpu 6.9 s; waited 10 s of 20 s wall for a slot (48%), 10 s summed over jobs) / FAILED (1 classes: test_lanes.BriefCarriesSteers) (start tree + this task's tests) [ran] [tree f01e9cd7e2a9] [world c30dcdb9a4] (2026-11-25T12:33:08Z)
- `python3 plugin/tests/run.py test_lanes -k BriefCarriesSteers` → exit 0 · Ran 3 tests in 3.1s (1 jobs, 16 at a time; slowest: BriefCarriesSteers 2s; cpu 2.3 s) / OK [ran] [tree f01e9cd7e2a9] [world c30dcdb9a4] (2026-11-25T12:33:08Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree f01e9cd7e2a9] (2026-11-25T12:35:40Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f01e9cd7e2a9] (2026-11-25T12:35:41Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BriefCarriesSteers` → exit 0 · Ran 3 tests in 1.6s (1 jobs, 16 at a time; slowest: BriefCarriesSteers 1s; cpu 1.4 s) / OK [ran] [tree 90dbca09ede1] [world c30dcdb9a4] (2026-11-25T21:46:45Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k BriefCarriesSteers` → exit 0 · Ran 3 tests in 1.6s (1 jobs, 16 at a time; slowest: BriefCarriesSteers 1s; cpu 1.4 s) / OK [ran] [tree 90dbca09ede1] [world c30dcdb9a4] (2026-11-25T21:46:45Z)
- (audit self) `merged on foreman/build through the land train's gates; hand close for the missing changelog line` → no findings [tree 90dbca09ede1] (2026-11-25T21:46:45Z)
## Log
- 2026-11-25T09:26:56Z created
- 2026-11-25T10:50:58Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6354.builder.md
- 2026-11-25T10:51:48Z focused
- 2026-11-25T10:51:48Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T10:53:10Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-25T10:53:16Z steer: red test committed 6c95668e9; implementation waits on T-6361's lanes.py lease; resume the same builder when T-6361 returns
- 2026-11-25T11:02:59Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-25T11:03:03Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-25T11:05:58Z lane pilot: lane pilot resolve gave up on the stopped lane after 2 tries (causes: no-commit, unknown): the lane waits for a person
- 2026-11-25T12:26:03Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a7f3c4354f9146ac6 removed, work kept on worktree-agent-a7f3c4354f9146ac6 — recovery 1 of 2: process ended with work uncommitted
- 2026-11-25T12:26:05Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6354.builder.md
- 2026-11-25T12:32:17Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a6ecbd24bdbab3a96: its start point is now this checkout's (was 23d923028); work done in the other is not in this diff
- 2026-11-25T12:32:17Z focused
- 2026-11-25T12:32:22Z focused
- 2026-11-25T12:43:07Z merged worktree-agent-a6ecbd24bdbab3a96 in merge train
- 2026-11-25T21:46:49Z affected tests waived: the land train ran the gates at merge
- 2026-11-25T21:46:50Z done
- 2026-11-25T21:46:51Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a6ecbd24bdbab3a96
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5960 [PERFORMANCE M, active, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- T-6297 [FIX S, done, 3 steps] Hand chores at reset 2026-11-25: (1) lane brief says 'fill every TODO in state/plans/ID.PLANS.json' but the Ward refuses every write there,…
- research brainstorm-catalogue-20261122: Source: brainstorm-20261122-113651, 536 distinct ideas (rounds 1-4, deepened, cross-bred), clustered into 42 capabilities. Every …
- decision 2026-10-31: [cites: user steer 2026-10-31: run the remaining independent missions in parallel lanes] Parallel Missions 5-8 (user steer 2026-10-31): fm lane refu…
## Close fields
CHANGELOG: A steer logged after planning reaches the builder brief, above the steps, newest first and capped.
## Files touched
- plugin/tests/test_lanes.py
- ANDON.md
- plugin/lib/sampo/lanes.py
