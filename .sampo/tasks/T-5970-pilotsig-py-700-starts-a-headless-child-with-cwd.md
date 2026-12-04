---
id: T-5970
type: SECURITY
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T20:09:54Z
updated: 2026-11-26T00:14:57Z
asked: derived
builder_model: sonnet
base: 58b7404c42941215cfbd654860e6d1e539d4c5a8
base_tree: 7955bfdb578fd12ec06392fbabfbf888d69ad664
predict_minutes: 10
predict_attempts: 1
plan0_at: 2026-11-22T20:14:47Z
plan0_scope: []
builder_returned: 2026-11-22T20:18:06Z
pilot_for: 2026-11-22T20:18:06Z
lane_stop: merged 2026-11-22T20:55:30Z
review_tree: 5ef13da4fbe7
changes_asked: a2e1b148d21935290
changes_asked_at: 2026-11-23T04:16:59Z
changes_asked_tree: 5ef13da4fbe7
reviewed_tip: c4c73bea6d131a099695c1fb3a527f1a29bc08fc
ptier: risky
ptier_why: SECURITY; sensitive: plugin/tests/test_guard.py; hook, guard, schema or migration path: plugin/tests/test_guard.py
verified: strong
unproven: [meaning]
---
# pilotsig.py ~700 starts a headless child with cwd=lane: --setting-sources user keeps the…
## Raw request
> pilotsig.py ~700 starts a headless child with cwd=lane: --setting-sources user keeps the lane's settings out, but check whether a builder-written CLAUDE.md in the lane still loads into that child and can steer it; if so run it from the trusted checkout with --add-dir like auditrun (T-5706)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the pilot's headless child (pilotsig.py ~700) never loads a lane-written CLAUDE.md or settings: it starts in a scratch cwd outside the repo, gets the lane via --add-dir (or keeps cwd=lane only where it must edit, with memory loading off and the ADDITIONAL_DIRECTORIES env dropped), proven by a test planting a root and nested CLAUDE.md and a settings hook in a lane — verify with `python3 plugin/tests/run.py test_pilotsig -k LaneConfig`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] read pilotsig.py ~700 and how auditrun (T-5706 round 4) isolates its reviewers; test-first in test_pilotsig with a planted lane; apply the same isolation, or if the child must edit in the lane, find the Claude Code switch that turns off memory loading and use it
## Resume here
## Docs impact
none: the _headless and _scratch_parent docstrings carry the rule
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_pilotsig --deadline 110` → exit 0 · Ran 21 tests in 16.0s (19 jobs, 16 at a time; slowest: HeadlessEdit.test_no_lane_named_refuses_every_write_even_inside_the_lane 6s, HeadlessEdit.test_the_run_is_confined_from_a_cwd_outside_the_lane 1s, HeadlessEdit.test_the_run_is_confined_from_the_trunk_checkout_as_its_cwd 1s; cpu 16.9 s; waited 5 s of 16 s wall for a slot (33%), 45 s summed over jobs); 6 more green in the cache / OK [ran] [tree 5ef13da4fbe7] [world c30dcdb9a4] (2026-11-22T20:17:05Z)
- (ac 1) `python3 plugin/tests/run.py test_pilotsig -k LaneConfig` → exit 0 · Ran 3 tests in 3.4s (1 jobs, 16 at a time; slowest: LaneConfig 1s; cpu 1.3 s) / OK [ran] [tree 5ef13da4fbe7] [world c30dcdb9a4] (2026-11-22T20:17:13Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 5ef13da4fbe7] (2026-11-26T00:01:36Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5ef13da4fbe7] (2026-11-26T00:01:36Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5ef13da4fbe7] (2026-11-26T00:01:37Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 5ef13da4fbe7] (2026-11-26T00:01:37Z)
- (ac 1) `python3 plugin/tests/run.py test_pilotsig -k LaneConfig` → exit 0 · Ran 3 tests in 1.4s (1 jobs, 16 at a time; slowest: LaneConfig 0s; cpu 1.1 s) / OK [ran] [tree 08276a5b833b] [world c30dcdb9a4] (2026-11-26T00:14:29Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c4c73bea6)` → as recorded before the merge, after lane tip c4c73bea6 [tree 08276a5b833b] (2026-11-26T00:14:29Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c4c73bea6)` → as recorded before the merge, after lane tip c4c73bea6 [tree 08276a5b833b] (2026-11-26T00:14:29Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c4c73bea6)` → as recorded before the merge, after lane tip c4c73bea6 [tree 08276a5b833b] (2026-11-26T00:14:29Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c4c73bea6)` → as recorded before the merge, after lane tip c4c73bea6 [tree 08276a5b833b] (2026-11-26T00:14:29Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c4c73bea6)` → as recorded before the merge, after lane tip c4c73bea6 [tree 08276a5b833b] (2026-11-26T00:14:29Z)
## Log
- 2026-11-22T20:09:54Z created
- 2026-11-22T20:14:31Z planned: it has criteria and steps
- 2026-11-22T20:14:34Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5970.builder.md
- 2026-11-22T20:14:47Z focused
- 2026-11-22T20:14:47Z predicted from its closes: 10 min, 1 attempt(s)
- 2026-11-22T20:18:07Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-22T20:25:10Z steer: folded into T-5706 round 6 (one hardened launcher for every headless claude child); the two automated security findings on pilotsig (add-dir skills, guard project from cwd) are handled there; close T-5970 when T-5706 lands
- 2026-11-22T20:55:30Z merged worktree-agent-a056d48dafe6098f9 in merge train
- 2026-11-26T00:14:34Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-26T00:14:39Z done
- 2026-11-26T00:14:39Z land: close commit pending
- 2026-11-26T00:14:55Z committed d8f4cd6f4 (1 file)
- 2026-11-26T00:14:57Z land: close committed
- 2026-11-26T00:14:57Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a056d48dafe6098f9
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5898 [FIX S, active, 2 steps] A headless claude -p run's prompt (a pilot run, a builder's probe: FOREMAN_PILOT_HEADLESS set or cwd in a lane worktree) is not intake: T…
- T-5960 [PERFORMANCE L, planned, 1 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- T-5569 [FEATURE L, planned, 1 steps] Lane autopilot (the user: 'get all tasks done in the queue faster ... genuinely…
- decision 2026-10-30: [revisited: testing cadence] [cites: the user's steer 2026-10-30: standing rules for the rest of the genesis run] [check: pending T-2158] Testing ca…
## Close fields
CHANGELOG: the lane pilot's headless resolver and builder start in a fresh private scratch folder outside the repo, read the lane through --add-dir and drop the switch that loads CLAUDE.md from an added folder, so a CLAUDE.md a builder wrote in the lane never loads into them (T-5970)
TITLE: Pilot headless run starts outside the repo, lane via --add-dir (T-5970)
LESSON: a repo-local cwd loads every CLAUDE.md under and above it: run a child on untrusted files from a private mkdtemp outside the repo, never /tmp, and name the files by absolute path
NUMBERS: none: a security fix, no metric
DOCS: none: the _headless and _scratch_parent docstrings carry the rule
LENSES: cost: one mkdtemp and rmtree per run x a few resolver runs a day x ~100 agents, negligible; error: no private scratch folder means no claude starts, fails closed; races: the scratch is removed in a finally, and a killed pilot leaves one empty 0700 folder; test: LaneConfig.test_a_lane_written_claude_md_or_settings_never_loads_into_the_run; input: lane file contents and names are data (absolute paths via realpath, memory-env prefix dropped), the scratch parent must be ours and not group- or world-writable
## Measurements
none: a security fix, no metric
## Lessons
- a repo-local cwd loads every CLAUDE.md under and above it: run a child on untrusted files from a private mkdtemp outside the repo, never /tmp, and name the files by absolute path
## Files touched
- plugin/tests/test_pilotsig.py
- plugin/lib/sampo/pilotsig.py
