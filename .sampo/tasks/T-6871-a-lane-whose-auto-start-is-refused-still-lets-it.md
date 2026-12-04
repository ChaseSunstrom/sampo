---
id: T-6871
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py]
depends_on: []
source: discovered
created: 2026-11-26T02:48:40Z
updated: 2026-11-26T03:35:02Z
asked: derived
builder_model: local
builder_local: jarvis
base: a8c3f967deeb82c66ab02af2bc38643676f568bc
base_tree: fa93d45b84c5bf2c3aa1f82fc5d3a36d25eae637
predict_minutes: 21
predict_attempts: 1
plan0_at: 2026-11-26T02:58:25Z
plan0_scope: [plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py]
builder_returned: 2026-11-26T03:01:19Z
pilot_for: 2026-11-26T03:01:19Z
review_tree: 088ec1b7c5dd
pilot_tip: 21e26de94fc3ff9eeaec5e066509505e9dc47d64
pilot_code: 39d00cbaae73
pilot_ok: [edge:21e26de94fc3ff9eeaec5e066509505e9dc47d64, operator:21e26de94fc3ff9eeaec5e066509505e9dc47d64]
changes_asked: lane-pilot
changes_asked_at: 2026-11-26T03:02:19Z
changes_asked_tree: 088ec1b7c5dd
pilot_outcome: exception
pilot_done_for: 2026-11-26T03:01:19Z
pilot_done_tip: 21e26de94fc3ff9eeaec5e066509505e9dc47d64
reviewed_tip: 0289bebc2b267504581c3b7274c5c7899842e84c
ptier: small
ptier_why: claimed S
accepted_tip: 0289bebc2b267504581c3b7274c5c7899842e84c
accepted_at: 1795662744.9
lane_stop: merged 2026-11-26T03:26:25Z
verified: strong
---
# A lane whose auto start is refused still lets its plan verbs through (task set/ac/step/show/block), instead of denying every Bash call
## Raw request
> A lane whose auto start is refused still lets its plan verbs through (task set/ac/step/show/block), instead of denying every Bash call
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] In a lane whose auto start is refused for a missing Approach, a Bash call of sampo task set ID --section Approach, task ac, task step, task show and task block is allowed; any other command is still denied with the refusal — verify with `python3 plugin/tests/run.py test_hooks -k StartRefusedPlanVerbs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red test: refused start denies sampo task set
2. [x] Allow the plan and state verbs past a refused start in the PreToolUse site at hooks.py:4616
## Resume here
<!-- auto -->
- 2026-11-26T02:59:24Z step 2/2: Allow the plan and state verbs past a refused start in the PreToolUse site at hooks.py:4616
- git: worktree-agent-a11030fc0fec92115; 2 uncommitted: plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py
- touched since last checkpoint: plugin/tests/test_hooks.py, plugin/lib/sampo/hooks.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_hooks -k StartRefusedPlanVerbs` → ✗ exit 1 · run.py: no test matches test_hooks with -k StartRefusedPlanVerbs [ran] [world c30dcdb9a4] (2026-11-26T02:48:58Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k StartRefusedPlanVerbs` → ✗ exit 1 · run.py: no test matches test_hooks with -k StartRefusedPlanVerbs [ran] [world c30dcdb9a4] (2026-11-26T02:50:48Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k StartRefusedPlanVerbs` → ✗ exit 1 · run.py: no test matches test_hooks with -k StartRefusedPlanVerbs [ran] [world c30dcdb9a4] (2026-11-26T02:55:36Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k StartRefusedPlanVerbs` → ✗ exit 1 · Ran 4 tests in 13.5s (1 jobs, 16 at a time; slowest: StartRefusedPlanVerbs 3s; cpu 7.1 s) / FAILED (1 classes: test_hooks.StartRefusedPlanVerbs) [ran] [tree 92321b27019a] [world c30dcdb9a4] (2026-11-26T02:59:07Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k StartRefusedPlanVerbs` → exit 0 · Ran 4 tests in 3.6s (1 jobs, 16 at a time; slowest: StartRefusedPlanVerbs 2s; cpu 3.0 s) / OK [ran] [tree 088ec1b7c5dd] [world c30dcdb9a4] (2026-11-26T03:00:02Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k StartRefusedPlanVerbs` → exit 0 · Ran 4 tests in 3.6s (1 jobs, 16 at a time; slowest: StartRefusedPlanVerbs 2s; cpu 3.0 s) / OK [ran] [tree 088ec1b7c5dd] [world c30dcdb9a4] (2026-11-26T03:00:02Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 088ec1b7c5dd] (2026-11-26T03:05:56Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 088ec1b7c5dd] (2026-11-26T03:05:58Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k StartRefused` → ✗ exit 1 · Ran 9 tests in 17.3s (1 jobs, 16 at a time; slowest: StartRefusedPlanVerbs 6s; cpu 5.7 s) / FAILED (1 classes: test_hooks.StartRefusedPlanVerbs) [ran] [tree f9eef6bcac16] [world c30dcdb9a4] (2026-11-26T03:10:43Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k StartRefused` → exit 0 · Ran 9 tests in 14.9s (1 jobs, 16 at a time; slowest: StartRefusedPlanVerbs 8s; cpu 6.7 s; waited 6 s of 15 s wall for a slot (39%), 6 s summed over jobs) / OK [ran] [tree 052051c17a19] [world c30dcdb9a4] (2026-11-26T03:11:29Z)
- `python3 plugin/tests/run.py test_hooks -k StartRefused` → ✗ exit 1 · Ran 9 tests in 23.3s (1 jobs, 16 at a time; slowest: StartRefusedPlanVerbs 6s; cpu 10.0 s; waited 6 s of 23 s wall for a slot (27%), 6 s summed over jobs) / FAILED (1 classes: test_hooks.StartRefusedPlanVerbs) (start tree + this task's tests) [ran] [tree 052051c17a19] [world c30dcdb9a4] (2026-11-26T03:12:01Z)
- `python3 plugin/tests/run.py test_hooks -k StartRefused` → exit 0 · Ran 9 tests in 7.2s (1 jobs, 16 at a time; slowest: StartRefusedPlanVerbs 5s; cpu 5.8 s) / OK [ran] [tree 052051c17a19] [world c30dcdb9a4] (2026-11-26T03:12:01Z)
- (audit adversary) `fm-reviewer (sonnet) tried chaining, quoting, $(), backticks, env prefix, other ids, approval/allow fields` → MEDIUM approved=/--allow/depends_on fixed in 0289bebc2 with tests; rest cleared [tree 052051c17a19] (2026-11-26T03:12:22Z)
- (audit edge) `fm-reviewer checked show lists/ranges/lowercase, no-task lanes, per-call git cost, retry memo` → 3 LOW fixed in 0289bebc2 with tests (9 OK) [tree 052051c17a19] (2026-11-26T03:12:22Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k StartRefusedPlanVerbs` → exit 0 · Ran 9 tests in 8.5s (1 jobs, 16 at a time; slowest: StartRefusedPlanVerbs 7s; cpu 6.5 s) / OK [ran] [tree dcbd3f3725b3] [world c30dcdb9a4] (2026-11-26T03:27:17Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0289bebc2)` → as recorded before the merge, after lane tip 0289bebc2 [tree dcbd3f3725b3] (2026-11-26T03:27:17Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0289bebc2)` → as recorded before the merge, after lane tip 0289bebc2 [tree dcbd3f3725b3] (2026-11-26T03:27:17Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0289bebc2)` → as recorded before the merge, after lane tip 0289bebc2 [tree dcbd3f3725b3] (2026-11-26T03:27:17Z)
## Log
- 2026-11-26T02:48:40Z created
- 2026-11-26T02:55:19Z set priority=urgent
- 2026-11-26T02:55:44Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6871.builder.md
- 2026-11-26T02:58:25Z focused
- 2026-11-26T02:58:25Z predicted from its closes: 21 min, 1 attempt(s)
- 2026-11-26T02:58:43Z focused
- 2026-11-26T03:07:31Z lane pilot: changes needed: intent, adversary, maintainer after 1 fix round (the fix session made no commit (it changed nothing): I can't record step 1 evidence: this session has no shell, so I can't run `sampo task evidence`, and nothing was verified. The fix round is blocked because the files I need to edit a
- 2026-11-26T03:09:01Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a11030fc0fec92115 (branch worktree-agent-a11030fc0fec92115 kept: not merged)
- 2026-11-26T03:09:24Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-aab332c60a10870af: its start point is now this checkout's (was 59c2fa735); work done in the other is not in this diff
- 2026-11-26T03:09:24Z focused
- 2026-11-26T03:09:34Z focused
- 2026-11-26T03:26:25Z merged worktree-agent-aab332c60a10870af in merge train
- 2026-11-26T03:27:25Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-26T03:27:31Z done
- 2026-11-26T03:27:31Z land: close commit pending
- 2026-11-26T03:35:00Z committed ea0fe13dc (1 file)
- 2026-11-26T03:35:01Z land: close committed
- 2026-11-26T03:35:02Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aab332c60a10870af
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6158 [FEATURE M, done, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)… — lesson: Bookkeeping a builder does by hand …
- T-5596 [PERFORMANCE M, planned, 4 steps] Self-healing refusals: when the guard or a gate refuses a call it names the exact…
- T-6095 [FEATURE S, active, 2 steps] pilotsig._verb (~259) and _run_headless (~899) call _kill_group on whatever Popen…
- decision 2026-11-25: [revisit: when plugin/lib/sampo/spawn.py changes @5c345a787e43] T-6308: a Workflow agent() stage with no model stays denied in every mode with the f…
- similar past tasks were M: consider --tier M
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_hooks.py
## Close fields
CHANGELOG: A lane whose auto start is refused still runs its own task's plan commands (set text, ac, step, show, block), so a missing plan can be written instead of deadlocking every tool call (T-6871)
LESSON: a refusal must leave open the one path that fixes what it refuses
WHY-NOT-CAUGHT: no test drove a refused auto start followed by the plan edit it asks for
LENSES: adversary chained/quoted/env/path commands return None, set refuses --allow and key=value; edge show ids uppercased and split; cost no git before the word shape matches
## Why not caught
no test drove a refused auto start followed by the plan edit it asks for
## Lessons
- a refusal must leave open the one path that fixes what it refuses
## Plan gaps
- failed first: step 1 Red test: refused start denies sampo task set
## Files touched
- plugin/tests/test_hooks.py
- plugin/lib/sampo/hooks.py
