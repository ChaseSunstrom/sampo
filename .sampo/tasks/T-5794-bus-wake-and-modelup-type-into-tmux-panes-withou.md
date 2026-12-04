---
id: T-5794
type: SECURITY
tier: S
status: done
priority: urgent
scope: []
depends_on: [T-5769]
source: discovered
created: 2026-11-22T09:34:31Z
updated: 2026-11-22T12:08:13Z
builder_model: sonnet
base: f58a3d4c791079083a8ee6b90c33ccaa6c063364
base_tree: 1cd2c0168645a23829afe840bfa9b8eac836ddce
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-22T10:06:51Z
plan0_scope: []
builder_returned: 2026-11-22T10:07:56Z
pilot_for: 2026-11-22T10:07:56Z
big_base: 20c90e4dd978f4bf397c3a492eb4d4b9b9c2cd4f
reviewed_tip: 4c7a58e983bebc5e3965e5974e0b50bd54ba280f
accepted_at: 1795344067.5
lane_stop: merged 2026-11-22T11:04:34Z
verified: strong
unproven: [docs]
---
# bus.wake and modelup type into tmux panes without tmuxpane.claude_here (only the context…
## Raw request
> bus.wake and modelup type into tmux panes without tmuxpane.claude_here (only the context keeper verifies the pane is the live Claude Code): give them the strict check, and test smith.Run.phase driving code_tick end to end (T-5769 follow-up)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] bus.wake and modelup's switch-back type into a pane only after tmuxpane.claude_here and the strict state pass: a bash pane, a pid mismatch and a reused pid get nothing typed — verify with `python3 plugin/tests/run.py test_bus test_modelup -k claude_here`
- [x] smith.Run.phase drives code_tick end to end and its keeper journal row appears — verify with `python3 plugin/tests/run.py test_keeper -k phase_drives`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: the three refusal cases for bus.wake and modelup, then call claude_here + state(strict) before send; then a test driving smith.Run.phase to the keeper row
## Resume here
## Docs impact
docs/map/files-lib-4.md (the fmtmuxpane line: ready, and who calls it)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_bus test_modelup -k claude_here 2>&1 | tail -40` → ✗ exit 1 · Ran 12 tests in 7.5s (2 jobs, 16 at a time; slowest: WakeStrict 1s, SwitchBack 1s; cpu 5.0 s) / FAILED (2 classes: test_bus.WakeStrict, test_modelup.SwitchBack) [ran] [tree 49e124b3f788] [world c30dcdb9a4] (2026-11-22T10:35:12Z)
- (step 1) `python3 plugin/tests/run.py test_bus test_modelup -k claude_here` → exit 0 · Ran 12 tests in 2.5s (2 jobs, 16 at a time; slowest: WakeStrict 1s, SwitchBack 1s; cpu 1.8 s) / OK [ran] [tree 4c6e55acc4ab] [world c30dcdb9a4] (2026-11-22T10:38:46Z)
- (ac 2) `python3 plugin/tests/run.py test_keeper -k phase_drives` → exit 0 · Ran 2 tests in 12.4s (2 jobs, 16 at a time; slowest: KeeperPhase.test_phase_drives_code_tick_and_its_keeper_row_is_in_the_journal 3s, KeeperPhase.test_phase_drives_code_tick_and_a_priced_profile_has_no_row 3s; cpu 5.4 s; waited 8 s of 12 s wall for a slot (65%), 8 s summed over jobs) / OK [ran] [tree 4c6e55acc4ab] [world c30dcdb9a4] (2026-11-22T10:39:00Z)
- `python3 plugin/tests/run.py test_bus test_modelup -k claude_here` → ✗ exit 1 · Ran 12 tests in 8.5s (2 jobs, 16 at a time; slowest: WakeStrict 1s, SwitchBack 1s; cpu 5.7 s) / FAILED (2 classes: test_bus.WakeStrict, test_modelup.SwitchBack) (start tree + this task's tests) [ran] [tree 4c6e55acc4ab] [world c30dcdb9a4] (2026-11-22T10:39:15Z)
- `python3 plugin/tests/run.py test_bus test_modelup -k claude_here` → exit 0 · Ran 12 tests in 2.9s (2 jobs, 16 at a time; slowest: WakeStrict 1s, SwitchBack 1s; cpu 1.8 s) / OK [ran] [tree 4c6e55acc4ab] [world c30dcdb9a4] (2026-11-22T10:39:15Z)
- (audit intent) `read tmuxpane.ready and both callers; claude_here and phase_drives criteria green` → pass: bus.wake and modelup type only into a verified live Claude Code pane with an empty box [tree 4c6e55acc4ab] (2026-11-22T10:41:05Z)
- (audit adversary) `checked a bash pane, a pid mismatch, a reused pid, no pid, a shell prompt, typed text and a dialog` → pass: each gets nothing typed [tree 4c6e55acc4ab] (2026-11-22T10:41:05Z)
- (audit edge) `checked a busy pane` → pass: wake now refuses a running turn instead of typing [tree 4c6e55acc4ab] (2026-11-22T10:41:05Z)
- (audit operator) `read the refusal reasons` → pass: why is returned (no pane, not a Claude Code screen, state) [tree 4c6e55acc4ab] (2026-11-22T10:41:06Z)
- (audit maintainer) `checked the shared check` → pass: one tmuxpane.ready for every typing caller; keeper keeps its own calls for its row reasons [tree 4c6e55acc4ab] (2026-11-22T10:41:06Z)
- (ac 1) `python3 plugin/tests/run.py test_bus test_modelup -k claude_here` → exit 0 · Ran 12 tests in 2.3s (2 jobs, 16 at a time; slowest: WakeStrict 1s, SwitchBack 1s; cpu 1.8 s) / OK [ran] [tree 1c6b1c340432] [world c30dcdb9a4] (2026-11-22T12:07:53Z)
- (ac 2) `python3 plugin/tests/run.py test_keeper -k phase_drives` → exit 0 · Ran 2 tests in 5.6s (1 jobs, 16 at a time; slowest: KeeperPhase 4s; cpu 4.1 s) / OK [ran] [tree 1c6b1c340432] [world c30dcdb9a4] (2026-11-22T12:07:53Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4c7a58e98)` → as recorded before the merge, after lane tip 4c7a58e98 [tree 1c6b1c340432] (2026-11-22T12:07:53Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4c7a58e98)` → as recorded before the merge, after lane tip 4c7a58e98 [tree 1c6b1c340432] (2026-11-22T12:07:53Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4c7a58e98)` → as recorded before the merge, after lane tip 4c7a58e98 [tree 1c6b1c340432] (2026-11-22T12:07:53Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4c7a58e98)` → as recorded before the merge, after lane tip 4c7a58e98 [tree 1c6b1c340432] (2026-11-22T12:07:53Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4c7a58e98)` → as recorded before the merge, after lane tip 4c7a58e98 [tree 1c6b1c340432] (2026-11-22T12:07:53Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4c7a58e98)` → as recorded before the merge, after lane tip 4c7a58e98 [tree 1c6b1c340432] (2026-11-22T12:07:53Z)
## Log
- 2026-11-22T09:34:31Z created
- 2026-11-22T09:49:58Z planned: it has criteria and steps
- 2026-11-22T10:06:31Z set priority=urgent
- 2026-11-22T10:06:34Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5794.builder.md
- 2026-11-22T10:06:51Z focused
- 2026-11-22T10:06:51Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-22T10:08:05Z set depends_on=['T-5769']
- 2026-11-22T10:08:28Z focused
- 2026-11-22T10:09:00Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a0f4b7e1e7b969ec0; ended 3 leftover processes: python3, ssh; 1 process still stands in the removed lane: 2870801 python3
- 2026-11-22T10:32:20Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5794.builder.md
- 2026-11-22T10:32:51Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-ada197e3febdbbc85: its start point is now this checkout's (was a8dbf161c); work done in the other is not in this diff
- 2026-11-22T10:32:51Z focused
- 2026-11-22T10:40:50Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T11:04:34Z merged worktree-agent-ada197e3febdbbc85 in merge train
- 2026-11-22T12:08:01Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T12:08:05Z done
- 2026-11-22T12:08:05Z land: close commit pending
- 2026-11-22T12:08:12Z committed b5fffe8a5 (1 file)
- 2026-11-22T12:08:13Z land: close committed
- 2026-11-22T12:08:13Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ada197e3febdbbc85
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-0777 [FEATURE M, done, 3 steps] Never idle without tmux: a plugin monitor streams this session's Foreman mail, and fm bus --wake prefers it over typing into tmux — les…
- T-5769 [PERFORMANCE M, active, 3 steps] Context keeper for the lead. When the lead session sits idle at a task boundary with…
- T-5210 [FEATURE M, planned, 2 steps] sampo code asks the council before each destructive or outward step
- decision 2026-09-26: T-0014 supersedes the tmux decision: Type=simple unit running claude remote-control directly (no TTY needed, verified live); fm serve status shows t…
- similar past tasks were M: consider --tier M
- the similar finished task took 3 steps
## Close fields
CHANGELOG: bus.wake and modelup's /model best switch-back now type into a tmux pane only after tmuxpane.claude_here and the strict idle screen check pass (a bash pane, a pid mismatch and a reused pid get nothing typed), and a test drives smith.Run.phase through code_tick to its keeper journal row (T-5794).
TITLE: bus.wake and modelup type only into a verified Claude Code pane (T-5794)
LESSON: every caller that types into a tmux pane takes the one shared check (tmuxpane.ready), not its own lighter look; and a call wrapped in except-pass needs a test that drives the real path to its visible effect.
NUMBERS: none: a safety check and tests, no measured quantity.
DOCS: docs/map/files-lib-4.md (the fmtmuxpane line: ready, and who calls it)
## Measurements
none: a safety check and tests, no measured quantity.
## Lessons
- every caller that types into a tmux pane takes the one shared check (tmuxpane.ready), not its own lighter look; and a call wrapped in except-pass needs a test that drives the real path to its visible effect.
## Files touched
- ANDON.md
- plugin/tests/test_bus.py
- plugin/tests/test_modelup.py
- plugin/lib/sampo/tmuxpane.py
- plugin/lib/sampo/bus.py
- plugin/lib/sampo/modelup.py
- plugin/tests/test_keeper.py
- plugin/lib/sampo/smith.py
- docs/map/files-lib-4.md
- plugin/lib/fmkeeper.py
- plugin/lib/fmtmuxpane.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/keeper.py
- plugin/tests/test_cost.py
- plugin/tests/test_hooks.py
- plugin/tests/test_sessions.py
