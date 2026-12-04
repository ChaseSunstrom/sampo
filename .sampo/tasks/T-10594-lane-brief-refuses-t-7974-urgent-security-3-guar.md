---
id: T-10594
type: FIX
tier: S
status: active
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-12-04T00:44:05Z
updated: 2026-12-04T00:45:31Z
asked: derived
builder: 2026-12-04T00:44:41Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_c820c60a-360-1
lane_branch: worktree-wf_c820c60a-360-1
base: 52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
base_tree: 241c7cf1b43de099d5a28e5842588c15fa7dbaed
predict_minutes: 15
predict_attempts: 1
plan0_at: 2026-12-04T00:45:01Z
plan0_scope: []
lane_started: 2026-12-04T00:45:31Z
---
# lane brief refuses T-7974 (urgent SECURITY, 3 guard escapes still open on trunk) as merged: _merged_in_head reads T-3538's commit 04fbdac271 ('T-3538: ...; fuzz escapes saved open (T-7974)') as T-7974's own work; a subject that starts with another task id belongs to that task
## Raw request
> lane brief refuses T-7974 (urgent SECURITY, 3 guard escapes still open on trunk) as merged: _merged_in_head reads T-3538's commit 04fbdac271 ('T-3538: ...; fuzz escapes saved open (T-7974)') as T-7974's own work; a subject that starts with another task id belongs to that task
## Interpretation
Reading 1 (chosen): lanes._merged_among (behind _merged_in_head, lanes.py:6715) counts a subject ending in '(T-N)' as T-N's own work. Commit 04fbdac271's subject is 'T-3538: ...; fuzz escapes saved open (T-7974)': it is T-3538's commit and only points at T-7974 as the follow-up, yet lane brief refuses T-7974 (urgent SECURITY: three guard fuzz escapes, rm -rf ~ through backticks in arithmetic, are still open on trunk) as merged. A subject that starts with a task id belongs to that task alone. Reading 2 (ruled out): a --force flag on brief; it would skip the T-3168 guard for every task instead of fixing the matcher.
## Assumptions (confidence)
## Acceptance criteria
- [ ] _merged_in_head is False for a task named only in the trailing parentheses of a commit whose subject starts with another task's id, and True for the task's own '<what> (ID)' and 'Merge ID:' commits — verify with `python3 plugin/tests/run.py test_lanes -k MergedInHeadOwner`
## Non-goals
## Approach (options → choice → why)
Option 1: in _merged_among, when a subject starts with 'T-NNNN:' (or 'Merge T-NNNN:'), count it only for that id. likely outcome: T-7974 briefs, T-3168's case still holds. Option 2: use-what-exists: the existing passing-mention skip list ('(ID part 1)', 'for ID'); add 'a subject owned by another id'. likely outcome: the same, smaller. Option 3: do-less: reword the old commit. fails if: history cannot be rewritten on trunk. Choice 2 (80%).
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test-first in test_lanes (class MergedInHeadOwner): 'T-3538: x (T-7974)' is T-3538's, not T-7974's; 'x (T-7974)' and 'Merge T-7974: x' are T-7974's  <- CURRENT
2. [ ] Change _merged_among in lanes.py so a subject that starts with a task id belongs to that task alone
3. [ ] Run test_lanes -k MergedInHeadOwner, test_lanes -k Merged, and test_docs test_left_out test_fast_equiv
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-04T00:44:05Z created
- 2026-12-04T00:44:22Z set priority=urgent
- 2026-12-04T00:44:41Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10594.builder.md
- 2026-12-04T00:45:01Z focused
- 2026-12-04T00:45:01Z predicted from its closes: 15 min, 1 attempt(s)
- 2026-12-04T00:45:22Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7974 [FIX M, planned, 4 steps] SECURITY: guard bypass: rm -rf ~ runs through a backtick inside an unquoted heredoc…
- T-6620 [FIX M, done, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py… — lesson: A state …
- T-6659 [FIX L, blocked, 9 steps] Batch: An active task's focus dropped without …; Merge train probes run each lane on the…; T-4487 follow-ups: a securit… — lesson: a fix…
- decision 2026-12-01: [confidence: 60%] [revisit: when plugin/lib/sampo/serve.py changes @58ab93a9473b] T-9304: the runner gate stays strict (only a Merge T-N: subject ma…
- similar past tasks were M: consider --tier M
- the similar finished task took 8 steps
