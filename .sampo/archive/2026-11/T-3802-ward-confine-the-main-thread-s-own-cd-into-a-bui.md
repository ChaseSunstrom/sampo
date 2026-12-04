---
id: T-3802
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T01:33:12Z
updated: 2026-11-08T04:06:56Z
base: b69c1086fb634d0982f0ebb6a20c4364356188b2
base_tree: 2c45c4b1edf5f53976f6e37cf18bb92c89057481
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-08T03:24:45Z
plan0_scope: []
lane_stop: merged 2026-11-08T03:52:26Z
lane_verified: c802d53ce437191602a8f5b219bc7a9ed4f73f81
verified: strong
---
# Ward confine: the main thread's own cd into a builder worktree (to run that lane's…
## Raw request
> Ward confine: the main thread's own cd into a builder worktree (to run that lane's tests) made the Ward treat the main session as that builder and refuse a write to the ops dir; the hook input's agent_id (present only for subagents) should decide who is a builder, not the cwd
## Interpretation
Reading 1 (taken): in a subagent builder's worktree (.claude/worktrees/agent-<id>, where Claude Code's worktree isolation puts it), only that subagent's calls carry an agent_id; a call without one there is the main session that cd'd in to run the lane's tests or merge main into it, and is no builder: the confine doesn't apply. A sampo lane new lane (foreman.lanes/T-…), which a headless builder works in with no agent_id, stays confined as before.
Reading 2 (ruled out): confine by agent_id alone everywhere: a headless builder's calls carry none, so its lane would lose the confine.
## Assumptions (confidence)
## Acceptance criteria
- [x] In a builder lane named agent-<id>, a call with no agent_id writes outside it; one with an agent_id is confined; a wt-T-… lane stays confined either way — verify with `nice -n 10 python3 plugin/tests/run.py test_builder -k writes_only_in_its_worktree`
## Non-goals
- Changing what a confined builder may write.
## Approach (options → choice → why)
1) In the hook's guard context, confine an agent-<id> worktree only for a call that has an agent_id. Likely outcome: the main thread's three refusals today (a priority-list write after a cd into a builder worktree) pass; a builder subagent is confined as before. Fails if: Claude Code ever sends a subagent's call without agent_id (then that subagent is unconfined there): the hook already relies on agent_id to tell subagents apart (T-1104, T-1110).
2) Use what exists: the refusal already says to report to the main thread; run commands with git -C or a subshell instead of cd. Likely outcome: the main thread keeps tripping it (three times in one evening).
3) Do less: record the session that launched each builder and exempt only that session: the payload's session_id is the parent's for subagents too (T-3422), so it can't tell them apart.

Choice 1 (85%): one condition where the confine is decided, keyed on the one field that tells a subagent from its parent.
## Risks and rollback
## Execution prompt
## Steps
1. [x] agent-<id> lanes confine only calls with an agent_id; test
## Resume here
## Docs impact
none: a guard rule
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_builder -k worktree` → ✗ exit 1 · Ran 6 tests in 2.3s (5 jobs, 16 at a time; slowest: Contract 0s, Flow 0s, Install 0s) / FAILED (1 classes: test_builder.Contract) [ran] [tree 28b67b43806b] [world 3c28630d6b] (2026-11-08T03:25:04Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_builder -k worktree` → exit 0 · Ran 6 tests in 1.0s (5 jobs, 16 at a time; slowest: Contract 0s, Flow 0s, Install 0s) / OK [ran] [tree 9a4440982f2f] [world 3c28630d6b] (2026-11-08T03:25:22Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_builder -k writes_only_in_its_worktree` → exit 0 · Ran 1 tests in 0.7s (1 jobs, 16 at a time; slowest: Contract 0s) / OK [ran] [tree 9a4440982f2f] [world 3c28630d6b] (2026-11-08T03:26:06Z)
- `python3 plugin/tests/run.py test_builder -k main_thread_in_a_subagent` → ✗ exit 1 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: Contract 0s) / FAILED (1 classes: test_builder.Contract) (start tree + this task's tests) [ran] [tree 9a4440982f2f] [world 3c28630d6b] (2026-11-08T03:26:10Z)
- `python3 plugin/tests/run.py test_builder -k main_thread_in_a_subagent` → exit 0 · Ran 1 tests in 0.7s (1 jobs, 16 at a time; slowest: Contract 0s) / OK [ran] [tree 9a4440982f2f] [world 3c28630d6b] (2026-11-08T03:26:10Z)
- (audit adversary) `a builder subagent's calls carry agent_id (the hooks already rely on it, T-1104/T-1110), so it stays confined in its agent-<id> worktree (test); only no-agent_id calls there go unconfined, which are the parent session's and get the normal guard (the lane's active task's grants); wt-/T- named lanes unchanged` → no issues [tree 9a4440982f2f] (2026-11-08T03:26:21Z)
- (audit intent) `the main session's ops-dir writes after a cd into a builder worktree pass; builders stay boxed` → no issues [tree 9a4440982f2f] (2026-11-08T03:26:21Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_builder -k writes_only_in_its_worktree` → exit 0 · Ran 1 tests in 0.9s (1 jobs, 16 at a time; slowest: Contract 0s) / OK [ran] [tree 5b972a398d5e] [world 3c28630d6b] (2026-11-08T04:03:33Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2cb2e9fb6)` → as recorded before the merge, after lane tip 2cb2e9fb6 [tree 5b972a398d5e] (2026-11-08T04:03:33Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2cb2e9fb6)` → as recorded before the merge, after lane tip 2cb2e9fb6 [tree 5b972a398d5e] (2026-11-08T04:03:33Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2cb2e9fb6)` → as recorded before the merge, after lane tip 2cb2e9fb6 [tree 5b972a398d5e] (2026-11-08T04:03:33Z)
## Log
- 2026-11-08T01:33:12Z created
- 2026-11-08T03:24:39Z lane: ~/.claude/foreman.lanes/T-3802 on foreman/T-3802
- 2026-11-08T03:24:43Z planned: it has criteria and steps
- 2026-11-08T03:24:45Z focused
- 2026-11-08T03:24:45Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-08T03:52:26Z merged foreman/T-3802 in merge train
- 2026-11-08T04:02:49Z verified: the full suite is green on a676c0028, which contains c802d53ce
- 2026-11-08T04:06:51Z done
- 2026-11-08T04:06:54Z committed 97bb44f66 (1 file)
- 2026-11-08T04:06:56Z lane removed: ~/.claude/foreman.lanes/T-3802
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3704 [FIX M, active, 1 steps] Agents never need rm for Sampo's own bookkeeping, and doctor names the prompts Claude Code itself will raise: a hook allow can't override…
- T-3757 [FIX M, active, 4 steps] Performance stays fixed: a CPU regression gate on every merge. The user asked why CPU is…
- T-3537 [FIX M, done, 3 steps] The Ward refused merging the build branch into a lane from inside that lane 5 times… — lesson: An exemption that trusts where a git command…
- decision 2026-10-04: T-0234 builder lanes: use Claude Code's Agent isolation worktree plus fm focus inside it, not fm lane's sibling folders
- similar past tasks were M: consider --tier M
- the similar finished task took 3 steps
## Close fields
CHANGELOG: The Ward no longer confines the main session as a builder when it has cd'd into a subagent builder's worktree (.claude/worktrees/agent-<id>) to run its tests or merge main in: there only the subagent's own calls, which carry an agent_id, are confined; lanes made by sampo lane new stay confined as before (T-3802)
TITLE: Ward: the main session visiting a builder's worktree isn't that builder (T-3802)
LESSON: Decide who is acting from the field that identifies the actor (the hook's agent_id), never from where the actor happens to stand (the cwd).
NUMBERS: none: no metric moves
DOCS: none: a guard rule
## Measurements
none: no metric moves
## Lessons
- Decide who is acting from the field that identifies the actor (the hook's agent_id), never from where the actor happens to stand (the cwd).
## Plan gaps
- failed first: step 1 agent-<id> lanes confine only calls with an agent_id; test
## Files touched
- CHANGELOG.md
- plugin/lib/sampo/hooks.py
- plugin/tests/test_builder.py
