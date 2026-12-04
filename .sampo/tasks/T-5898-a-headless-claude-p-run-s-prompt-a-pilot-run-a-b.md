---
id: T-5898
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T16:45:46Z
updated: 2026-11-26T00:11:29Z
asked: derived
builder_model: sonnet
base: dc756326dabd5aba7950fb2da6fd7e898fc93790
base_tree: b82a46a6e6478e5c02ff1b95989ce1532fc58591
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T16:46:10Z
plan0_scope: []
builder_returned: 2026-11-22T17:38:02Z
pilot_for: 2026-11-22T17:38:02Z
lane_stop: merged 2026-11-22T18:06:37Z
inferred_deps: [T-5889]
inferred_why: T-5889: named in its request
review_tree: f71238fa5b86
reviewed_tip: 72d4d00d2094e0d57833711ddac4d1d0ad1623f1
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py; hook, guard, schema or migration path: plugin/lib/fmguard.py
verified: strong
---
# A headless claude -p run's prompt (a pilot run, a builder's probe: FOREMAN_PILOT_HEADLESS set or cwd in a lane worktree) is not intake: T-5889's probe prompt 'Write scratch probe file a.txt' became T-5892, source user, active in the main project, and its step notes leaked into the builder's hook context
## Raw request
> A headless claude -p run's prompt (a pilot run, a builder's probe: FOREMAN_PILOT_HEADLESS set or cwd in a lane worktree) is not intake: T-5889's probe prompt 'Write scratch probe file a.txt' became T-5892, source user, active in the main project, and its step notes leaked into the builder's hook context
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a UserPromptSubmit from a headless pilot run or a lane-cwd session creates no task in the main project — verify with `python3 plugin/tests/run.py test_hooks -k HeadlessNoIntake`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test
2. [x] skip intake when HEADLESS_ENV is set or cwd is a lane worktree
## Resume here
## Docs impact
none: internal hook behaviour, no user-facing doc names this rule
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_hooks -k HeadlessNoIntake` → ✗ exit 1 · Ran 3 tests in 4.0s (1 jobs, 16 at a time; slowest: HeadlessNoIntake 1s; cpu 3.5 s) / FAILED (1 classes: test_hooks.HeadlessNoIntake) [ran] [tree b70700b0fa59] [world c30dcdb9a4] (2026-11-22T17:36:28Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k HeadlessNoIntake.test_a_user_prompt_in_the_main_checkout_still_makes_its_task` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: HeadlessNoIntake 0s; cpu 0.9 s) / OK [ran] [tree b70700b0fa59] [world c30dcdb9a4] (2026-11-22T17:36:31Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k HeadlessNoIntake -k NoTaskGate -k UserPromptSubmit` → exit 0 · Ran 54 tests in 9.2s (37 jobs, 16 at a time; slowest: NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 8s, NoTaskGateKinds 5s, NoTaskGateMulti.test_the_task_foreman_made_closes_at_stop_when_every_python_start_takes_0_4_s 4s; cpu 32.3 s) / OK [ran] [tree f71238fa5b86] [world c30dcdb9a4] (2026-11-22T17:36:51Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k HeadlessNoIntake` → exit 0 · Ran 3 tests in 2.4s (1 jobs, 16 at a time; slowest: HeadlessNoIntake 1s; cpu 1.6 s) / OK [ran] [tree f71238fa5b86] [world c30dcdb9a4] (2026-11-22T17:36:56Z)
- `python3 plugin/tests/run.py test_hooks -k HeadlessNoIntake` → ✗ exit 1 · Ran 3 tests in 5.9s (1 jobs, 16 at a time; slowest: HeadlessNoIntake 1s; cpu 5.1 s) / FAILED (1 classes: test_hooks.HeadlessNoIntake) (start tree + this task's tests) [ran] [tree f71238fa5b86] [world c30dcdb9a4] (2026-11-22T17:37:07Z)
- `python3 plugin/tests/run.py test_hooks -k HeadlessNoIntake` → exit 0 · Ran 3 tests in 2.4s (1 jobs, 16 at a time; slowest: HeadlessNoIntake 1s; cpu 1.7 s) / OK [ran] [tree f71238fa5b86] [world c30dcdb9a4] (2026-11-22T17:37:07Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree f71238fa5b86] (2026-11-25T23:57:09Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f71238fa5b86] (2026-11-25T23:57:10Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f71238fa5b86] (2026-11-25T23:57:11Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f71238fa5b86] (2026-11-25T23:57:11Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k HeadlessNoIntake` → exit 0 · Ran 3 tests in 2.2s (1 jobs, 16 at a time; slowest: HeadlessNoIntake 1s; cpu 1.8 s) / OK [ran] [tree bcc224e8e682] [world c30dcdb9a4] (2026-11-26T00:11:06Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 72d4d00d2)` → as recorded before the merge, after lane tip 72d4d00d2 [tree bcc224e8e682] (2026-11-26T00:11:06Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 72d4d00d2)` → as recorded before the merge, after lane tip 72d4d00d2 [tree bcc224e8e682] (2026-11-26T00:11:06Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 72d4d00d2)` → as recorded before the merge, after lane tip 72d4d00d2 [tree bcc224e8e682] (2026-11-26T00:11:06Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 72d4d00d2)` → as recorded before the merge, after lane tip 72d4d00d2 [tree bcc224e8e682] (2026-11-26T00:11:06Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 72d4d00d2)` → as recorded before the merge, after lane tip 72d4d00d2 [tree bcc224e8e682] (2026-11-26T00:11:06Z)
## Log
- 2026-11-22T16:45:46Z created
- 2026-11-22T16:45:52Z set priority=urgent
- 2026-11-22T16:45:53Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5898.builder.md
- 2026-11-22T16:46:10Z focused
- 2026-11-22T16:46:10Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T16:58:03Z focused
- 2026-11-22T17:38:03Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T18:06:37Z merged worktree-agent-a1d5dfb6f63070936 in merge train
- 2026-11-26T00:11:17Z done
- 2026-11-26T00:11:17Z land: close commit pending
- 2026-11-26T00:11:27Z committed 848468513 (1 file)
- 2026-11-26T00:11:28Z land: close committed
- 2026-11-26T00:11:29Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a1d5dfb6f63070936
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5889 [SECURITY M, active, 4 steps] Headless pilot runs can't edit any file in this repo: claude -p runs with --permission-mode acceptEdits, and the whole repo lives un…
- T-5894 [SECURITY M, planned, 4 steps] sampo run sessions and draft runs get the headless builder confinement and the T-5889 permission mode: serve._claude_cmd and draft.…
- T-3704 [FIX M, done, 1 steps] Agents never need rm for Sampo's own bookkeeping, and doctor names the prompts Claude Code itself will raise: a hook allow can't override C…
- decision 2026-11-14: Disk at 100% (1.5 GB free) stopped the merge train: freed 4 GB with sampo tidy --apply, sampo lane rm on 10 clean lanes already on the trunk, and gi…
## Close fields
CHANGELOG: A headless pilot run's prompt, or a prompt from a session in a lane worktree, no longer becomes a task in the main project (T-5898).
TITLE: Headless pilot and lane prompts make no task in the main project (T-5898)
LESSON: When a rule treats an unattended run's one request as its work, also ask who sent the prompt: Sampo's own runs inside a lane must be excluded from intake.
NUMBERS: none: a behaviour fix with no metric
DOCS: none: internal hook behaviour, no user-facing doc names this rule
WHY-NOT-CAUGHT: none: the first-edit task shortcut was tested only for user prompts, and no test covered a prompt Sampo sent itself.
## Measurements
none: a behaviour fix with no metric
## Why not caught
none: the first-edit task shortcut was tested only for user prompts, and no test covered a prompt Sampo sent itself.
## Lessons
- When a rule treats an unattended run's one request as its work, also ask who sent the prompt: Sampo's own runs inside a lane must be excluded from intake.
