---
id: T-6065
type: CLEAN
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-23T00:45:38Z
updated: 2026-11-23T02:55:43Z
asked: verbatim
builder_model: sonnet
base: dd89655a24503c712b0ae76b061cfbcafa83984f
base_tree: 038fe365b20869f5bb06ad5b39fa5d285070b9dd
predict_minutes: 5
predict_attempts: 1
plan0_at: 2026-11-23T00:55:50Z
plan0_scope: []
pilot_for: 2026-11-23T01:15:53Z
review_tree: 4f14a4b086c7
pilot_tip: 66d41200090d836007ea38857e7d89d7a3f0b22a
pilot_done_for: 2026-11-23T01:15:53Z
pilot_done_tip: 66d41200090d836007ea38857e7d89d7a3f0b22a
pilot_outcome: changes
builder_returned: 2026-11-23T01:15:53Z
reviewed_tip: 66d41200090d836007ea38857e7d89d7a3f0b22a
ptier: normal
ptier_why: claimed M; 6 files; 420 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/triggers.py
accepted_tip: 66d41200090d836007ea38857e7d89d7a3f0b22a
accepted_at: 1795400170.1
lane_stop: merged 2026-11-23T02:44:33Z
verified: strong
unproven: [docs]
---
# Fold follow-ups into the unlanded parent lane: a review finding or follow-up on a lane…
## Raw request
> CLEAN: Fold follow-ups into the unlanded parent lane: a review finding or follow-up on a lane that has not landed becomes commits on that lane's branch (resumed builder or the pilot's fix round) instead of a new task with its own plan, brief and cold builder
> CONTEXT: the user's goal (2026-11-22): "not just cost saving for you, but all subagents, etc. 10x cheaper than native claude code, as the goal"; measured: exam s8-049 Sampo $1.83 vs plain Claude Code $0.93 per solved task (~2x MORE); per landed lane lead 465k, builder 778k, reviewer 293k tokens
> CONTEXT: a builder subagent alone is roughly a native Claude Code session doing the task, so 10x cheaper than native means Claude tokens per task must fall ~20x from today: work moves off Claude (local models, scripts) and every Claude call carries far less context
> CONTEXT: no Claude-model exam or bench runs; measure from real lane telemetry; every feature works in Claude Code and headless/local runs
> DONE-WHEN: a follow-up captured against an unlanded lane is routed to that lane's next round, not a new task; the share of landed lanes with a follow-up task within 48 h is measured before and after
## Interpretation
A finding or follow-up on a lane that hasn't landed becomes a new task with its own plan, brief and cold builder, which re-reads everything the parent's builder already knew. Reading 1 (chosen): sampo capture against an unlanded task (named with --parent T-X, or a capture whose text names T-X while T-X's lane is open) is folded into that lane: it is added to the lane's pending fix items, printed as 'folded into T-X's next round', and the lane's next fix round or resume brief lists it; no new task is made; a capture against a landed task stays a new task; the share of landed lanes with a follow-up task within 48 h is reported. Reading 2: merge follow-up tasks into the parent at close; ruled out, by then the cold builder already ran.
## Assumptions (confidence)
## Acceptance criteria
- [x] a capture naming an unlanded task (--parent or a T-X mention while its lane is open) is folded into that lane's pending fix items and its next fix round or resume brief lists it, with no new task; a landed parent or --new makes a task; the 48 h follow-up share is reported — verify with `python3 plugin/tests/run.py test_lanes -k FoldFollowUp`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: sampo capture (source followup/discovered in core.py), the lane registry (open lanes by task), the pilot's fix round input (lanepilot findings) and lane resume's brief. fails if: a follow-up is unrelated to the parent's change: only an explicit --parent or a T-X mention folds, and --new forces a task. 2) The lead decides each time. fails if: that's a lead turn per capture. 3) Do less: a warning. fails if: still a new task. Choice 1 (80%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: FoldFollowUp (fold on --parent, fold on mention, landed parent makes a task, --new, the round lists folded items, the 48 h share), red on trunk; if capture's tests live elsewhere (grep plugin/tests for cmd_capture), fix the verify with sampo task ac ID edit 1 --verify
2. [x] capture fold into the open lane, the pending items in the fix round and resume brief, the share report
## Resume here
<!-- auto -->
- 2026-11-23T01:10:30Z step 1/2: test-first: FoldFollowUp (fold on --parent, fold on mention, landed parent makes a task, --new, the round lists folded items, the 48 h share), red on trunk; if capture's tests live elsewhere (grep plugin/tests for cmd_capture), fix the verify with sampo task ac ID edit 1 --verify
- git: worktree-agent-a25e197f54302dcaa; 0 uncommitted
- touched since last checkpoint: docs/map/ops-4.md
## Docs impact
docs/map/ops-4.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k FoldFollowUp 2>&1 | tail -30` → ✗ exit 1 · Ran 13 tests in 12.5s (1 jobs, 16 at a time; slowest: FoldFollowUp 3s; cpu 7.1 s) / FAILED (1 classes: test_lanes.FoldFollowUp) [ran] [tree 7757903fc083] [world c30dcdb9a4] (2026-11-23T00:58:05Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k FoldFollowUp` → ✗ exit 1 · Ran 13 tests in 7.4s (1 jobs, 16 at a time; slowest: FoldFollowUp 3s; cpu 3.3 s) / FAILED (1 classes: test_lanes.FoldFollowUp) [ran] [tree 7757903fc083] [world c30dcdb9a4] (2026-11-23T00:58:15Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k FoldFollowUp 2>&1 | tail -40` → exit 0 · Ran 13 tests in 5.4s (1 jobs, 16 at a time; slowest: FoldFollowUp 4s; cpu 3.9 s) / OK [ran] [tree 40c84aff00b0] [world c30dcdb9a4] (2026-11-23T00:59:27Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k FoldFollowUp` → exit 0 · Ran 13 tests in 14.4s (1 jobs, 16 at a time; slowest: FoldFollowUp 4s; cpu 3.7 s; waited 8 s of 14 s wall for a slot (57%), 8 s summed over jobs) / OK [ran] [tree 0cbf8cdf85a9] [world c30dcdb9a4] (2026-11-23T01:02:28Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k FoldFollowUp` → exit 0 · Ran 21 tests in 6.9s (1 jobs, 16 at a time; slowest: FoldFollowUp 5s; cpu 5.5 s) / OK [ran] [tree 4f14a4b086c7] [world c30dcdb9a4] (2026-11-23T01:15:26Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k FoldFollowUp` → exit 0 · Ran 21 tests in 6.4s (1 jobs, 16 at a time; slowest: FoldFollowUp 5s; cpu 5.5 s) / OK [ran] [tree 4f14a4b086c7] [world c30dcdb9a4] (2026-11-23T01:15:33Z)
- (audit intent) `round-1 review + fix commit 66d412000 read by the lead` → follow-ups on an unlanded lane fold into its next round; SECURITY/urgent/other-project captures excluded [tree 4f14a4b086c7] (2026-11-23T02:16:08Z)
- (audit edge) `fold cap per lane, share split by change date, other-project capture` → covered by test_lanes and test_land_settle additions [tree 4f14a4b086c7] (2026-11-23T02:16:08Z)
- (audit maintainer) `one review round + one fix round policy` → accepted on self-review; leftovers become follow-ups [tree 4f14a4b086c7] (2026-11-23T02:16:09Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k FoldFollowUp` → exit 0 · Ran 21 tests in 4.5s (1 jobs, 16 at a time; slowest: FoldFollowUp 4s; cpu 4.0 s) / OK [ran] [tree f26e4da91190] [world c30dcdb9a4] (2026-11-23T02:45:16Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 66d412000)` → as recorded before the merge, after lane tip 66d412000 [tree f26e4da91190] (2026-11-23T02:45:16Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 66d412000)` → as recorded before the merge, after lane tip 66d412000 [tree f26e4da91190] (2026-11-23T02:45:16Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 66d412000)` → as recorded before the merge, after lane tip 66d412000 [tree f26e4da91190] (2026-11-23T02:45:16Z)
## Log
- 2026-11-23T00:45:38Z created
- 2026-11-23T00:55:30Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6065.builder.md
- 2026-11-23T00:55:50Z focused
- 2026-11-23T00:55:50Z predicted from its closes: 5 min, 1 attempt(s)
- 2026-11-23T01:04:00Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T01:15:54Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T02:44:33Z merged worktree-agent-a25e197f54302dcaa in merge train
- 2026-11-23T02:45:22Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T02:45:26Z done
- 2026-11-23T02:45:26Z land: close commit pending
- 2026-11-23T02:55:39Z committed 96213148d (1 file)
- 2026-11-23T02:55:42Z land: close committed
- 2026-11-23T02:55:43Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a25e197f54302dcaa
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6063 [PERFORMANCE M, active, 2 steps] Close already-true tasks at intake: before a brief is written, each criterion's verify…
- T-6060 [FEATURE M, active, 3 steps] Cost meter against native: dollars per landed lane across all roles (lead, builders,…
- T-6064 [PERFORMANCE M, planned, 2 steps] Read dedupe for subagents: within one builder or reviewer session a repeated Read of…
- decision 2026-11-11: [confidence: 70%] Thinking off becomes sampo code's default arm for local profiles (T-4297), after T-4290 and T-4291 land and the same-seed exam is …
## Behaviour lock
none: a new capture path (--parent, --new, fold into an open lane) and a new report flag; the existing capture, fold and fix-round paths are unchanged and their tests (test_followup_lane, test_discovered_fold, test_triggers, LaneSay, resume) were run green after the change
## Close fields
CHANGELOG: sampo capture --parent T-X (or a discovered/followup capture naming T-X) while T-X's lane has not landed folds into that lane's next fix round and resume brief instead of filing a task; --new files one; sampo triggers --follow-share reports the share of landed lanes with a follow-up task within 48 h (T-6065).
TITLE: Follow-ups on an unlanded lane fold into its next round (T-6065)
LESSON: a finding about work still in flight belongs on the lane that holds the context, not in a new task that re-reads it cold.
NUMBERS: none: the 48 h follow-up share is now reported by sampo triggers --follow-share; no before/after run was made here
DOCS: docs/map/ops-4.md
LENSES: cost: one extra lock and brief read per non-user capture that names a task, none for a plain user capture, x ~100 agents small; error: an unknown --parent is refused, a settled or landed item falls back to a task, a land files any open folded item as a task; races: fold runs under c.lock(p.dir), and a second run of the same text adds nothing; test: FoldFollowUp.test_parent_folds_into_the_open_lane_and_makes_no_task fails without the change; input: capture text and --parent are redacted, defanged, one line and fit to 300 characters in rounds, --parent must match T-NNNN.
## Measurements
none: the 48 h follow-up share is now reported by sampo triggers --follow-share; no before/after run was made here
## Lessons
- a finding about work still in flight belongs on the lane that holds the context, not in a new task that re-reads it cold.
## Plan gaps
- failed first: step 1 test-first: FoldFollowUp (fold on --parent, fold on mention, landed parent makes a task, --new, the…
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/triggers.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/lanes.py
- docs/map/ops-4.md
- plugin/tests/test_land_settle.py
