---
id: T-9675
type: FIX
tier: M
status: active
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/tests/test_cli.py, plugin/tests/test_train.py]
depends_on: []
source: discovered
created: 2026-12-01T20:57:14Z
updated: 2026-12-03T23:40:21Z
asked: derived
builder: 2026-12-01T21:00:47Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
inferred_deps: [T-5041]
inferred_why: T-5041: named in its request
lane: ~/.claude/foreman.lanes/T-9675
lane_branch: foreman/T-9675
base: 6cb83238f2204ea6dea7cc00345ed47f287f7c07
base_tree: 9381bab070d3d04095d05110147c9a544f58992e
lane_born: 2026-12-03T05:33:37Z
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-12-03T05:33:46Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/tests/test_cli.py, plugin/tests/test_train.py]
lane_started: 2026-12-03T05:34:21Z
reviewed_tip: 98535ef8efac135d144d01bc94e51019a4577d86
ptier: small
ptier_why: M, 2 file(s), 40 changed lines, linked tests
accepted_tip: 98535ef8efac135d144d01bc94e51019a4577d86
accepted_at: 1796341221.2
---
# Phantom touches refuse closes: the scope check counts files from the edit log that the lane's own diff never changed (T-5041: test_context_tax.py; T-5150: seven files incl. mods/sampo-ui hooks), so a clean lane needs a hand scope line
## Raw request
> Phantom touches refuse closes: the scope check counts files from the edit log that the lane's own diff never changed (T-5041: test_context_tax.py; T-5150: seven files incl. mods/sampo-ui hooks), so a clean lane needs a hand scope line
## Interpretation
Reading 1 (taken): a lane close should judge only what the lane's merge would change, so a file in the edit log that the lane's diff against its base never changed is not an edit of this task and must not refuse the close (T-5041: test_context_tax.py; T-5150: seven files). Reading 2 (ruled out): the edit log is right and the lane really edited those files then reverted them; ruled out because the lane diffs of T-5041 and T-5150 hold no such files at any commit, and T-3905 shows the log credits a session's active task with edits made in other lanes.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A lane whose diff stays in scope closes though its edit log names an outside file the diff never changed — verify with `python3 plugin/tests/run.py test_cli -k PhantomTouch`
- [ ] An outside file the lane's diff does change is still refused — verify with `python3 plugin/tests/run.py test_cli -k PhantomTouch`
## Non-goals
## Approach (options → choice → why)
1. Intersect the touched files with git diff --name-only base...tip of the task's lane (or its merged range) inside cli._task_view before _scope_gaps sees them; fails if: a task with no lane (main-thread work) loses real touches, so only apply when a lane or merged range exists. 2. Use what exists: core.scope_reason_covers already accepts a scope log line; have the land write that line automatically when the diff excludes the file; fails if: it hides a real outside edit made after the line, and it writes state on a read path. 3. Fix the cause in the edit log (T-3905: credit edits to the lane's own task by worktree path); fails if: old logs keep the phantom entries, so closes of existing lanes stay refused. 4. Do less: keep hand scope lines; fails if: every runner close with a phantom file needs the lead, as T-5041 and T-5150 did. Choice 1 (75%): it is the smallest change at the one point all four callers (cli.py:1275, 2078; train.py:6758, 8001) share, it fixes existing lanes at once, and 3 stays with T-3905.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_lane_train.py, CHANGELOG.md, plugin/lib/sampo/core.py, plugin/tests/test_lanes.py; past FIXes T-6188, T-6677, T-6723, T-6768, T-6845.
## Execution prompt
## Steps
1. [x] Failing test: fixture lane, edit log names an outside file, lane diff only in scope
2. [x] Intersect the touches with the lane diff in _task_view or _scope_gaps for all four callers
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_cli -k PhantomTouch` → ✗ exit 1 · run.py: no test matches test_cli with -k PhantomTouch [ran] [world c30dcdb9a4] (2026-12-01T21:00:32Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k PhantomTouch` → ✗ exit 1 · run.py: no test matches test_cli with -k PhantomTouch [ran] [world c30dcdb9a4] (2026-12-01T21:00:32Z)
- (step 1) `python3 plugin/tests/run.py --deadline 800 test_cli -k PhantomTouch` → exit 0 · Ran 2 tests in 26.4s (1 jobs, 14 at a time; slowest: PhantomTouch 13s; cpu 3.1 s) / OK [ran] [tree e9eedfd9fe23] [world c30dcdb9a4] (2026-12-03T05:51:42Z)
- (step 2) `python3 plugin/tests/run.py --deadline 800 test_cli -k PhantomTouch` → exit 0 · Ran 2 tests in 19.3s (1 jobs, 14 at a time; slowest: PhantomTouch 7s; cpu 2.9 s) / OK [ran] [tree e9eedfd9fe23] [world c30dcdb9a4] (2026-12-03T05:52:23Z)
- (ac 1) `cd ~/.claude/foreman.lanes/T-9675 && nice -n 15 python3 plugin/tests/run.py test_cli -k PhantomTouch 2>&1 | tail -15` → exit 0 · Ran 2 tests in 6.4s (1 jobs, 16 at a time; slowest: PhantomTouch 2s; cpu 3.3 s) / OK [ran] [tree c9740607d32e] [world c30dcdb9a4] (2026-12-03T14:58:55Z)
- (ac 2) `cd ~/.claude/foreman.lanes/T-9675 && nice -n 15 python3 plugin/tests/run.py test_cli -k PhantomTouch 2>&1 | tail -15` → exit 0 · Ran 2 tests in 6.4s (1 jobs, 16 at a time; slowest: PhantomTouch 2s; cpu 3.3 s) / OK [ran] [tree c9740607d32e] [world c30dcdb9a4] (2026-12-03T14:58:55Z)
- `nice -n 15 python3 plugin/tests/run.py test_cli -k PhantomTouch` → ✗ exit 1 · Ran 2 tests in 19.8s (1 jobs, 16 at a time; slowest: PhantomTouch 2s; cpu 7.9 s; waited 7 s of 20 s wall for a slot (37%), 7 s summed over jobs) / FAILED (1 classes: test_cli.PhantomTouch) (start tree + this task's tests) [ran] [tree c9740607d32e] [world c30dcdb9a4] (2026-12-03T14:59:41Z)
- `nice -n 15 python3 plugin/tests/run.py test_cli -k PhantomTouch` → exit 0 · Ran 2 tests in 2.9s (1 jobs, 16 at a time; slowest: PhantomTouch 1s; cpu 2.2 s) / OK [ran] [tree c9740607d32e] [world c30dcdb9a4] (2026-12-03T14:59:41Z)
- (audit intent) `builder self-review at tip 98535ef8ef; lead check: trunk merged, criteria and repo-shape re-run in the lane` → python3 plugin/tests/run.py test_cli -k PhantomTouch: 2 tests OK; task prove: red on start tree, green now; touches intersected with the change's own file list in _task_view, both criteria covered [tree c9740607d32e] (2026-12-03T14:59:48Z)
- (audit adversary) `builder self-review at tip 98535ef8ef; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read the _task_view diff and _OwnView use: the filter only drops edit-log files absent from the task's own change (worktree plus commits), so a real outside edit stays in the diff and is still refused; git unable to say keeps the touches (fail closed); no guard, secret or injection surface [tree c9740607d32e] (2026-12-03T14:59:49Z)
- (audit edge) `builder self-review at tip 98535ef8ef; lead check: trunk merged, criteria and repo-shape re-run in the lane` → PhantomTouch passes both ways (phantom file closes, real outside file refused); no-lane tasks keep their touches since the filter runs only inside the base branch; deleted/untracked cases handled by existing T-3550 code after the filter [tree c9740607d32e] (2026-12-03T14:59:49Z)
- (audit intent) `builder self-review at tip 98535ef8; lead check: trunk merged (already up to date), criteria and repo-shape re-run in the lane` → PhantomTouch 2 tests OK; test_docs test_left_out test_fast_equiv 162 tests OK; diff filters edit-log touches to the lane diff files, matching the criteria [tree c9740607d32e] (2026-12-03T23:40:11Z)
- (audit adversary) `builder self-review at tip 98535ef8; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read cli.py _task_view diff: touches filtered only when git diff is readable (fail closed otherwise); a changed outside file stays refused (test 2); not guard code; no secfindings section [tree c9740607d32e] (2026-12-03T23:40:12Z)
- (audit edge) `builder self-review at tip 98535ef8; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: git unreadable keeps log touches; no-lane tasks unaffected unless base exists, then judged on the diff vs base; both PhantomTouch tests OK [tree c9740607d32e] (2026-12-03T23:40:12Z)
## Log
- 2026-12-01T20:57:14Z created
- 2026-12-01T21:00:47Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9675.builder.md
- 2026-12-03T05:33:37Z lane: ~/.claude/foreman.lanes/T-9675 on foreman/T-9675
- 2026-12-03T05:33:46Z focused
- 2026-12-03T05:33:46Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-12-03T05:34:51Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6620 [FIX M, done, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py… — lesson: A state …
- T-6659 [FIX L, blocked, 9 steps] Batch: An active task's focus dropped without …; Merge train probes run each lane on the…; T-4487 follow-ups: a securit… — lesson: a fix…
- T-8316 [FIX M, done, 8 steps] Batch: FIX: test_bench_hooks HotPathImports fa…; A task finished inside its lane commits…; Lane gates measure a task's … — lesson: a fast-f…
- decision 2026-11-30: T-8309 red_after_merge: the four failing test_lane_train classes (Covered.test_a_green_owner_probe…, Train.test_map_rewrite_on_both_sides…, Train.te…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-12-01): plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/tests/test_cli.py, plugin/tests/test_train.py; re-ground the plan against them before editing
