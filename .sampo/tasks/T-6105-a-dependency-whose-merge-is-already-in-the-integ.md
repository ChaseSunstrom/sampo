---
id: T-6105
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-23T03:02:05Z
updated: 2026-11-23T04:32:57Z
asked: verbatim
builder_model: haiku
base: 479fdefa0485a992739e5f9c9bf13f1c4ca40311
base_tree: 38623f1b71197360d80e6454502ec4761abc9ef8
predict_minutes: 42
predict_attempts: 1
plan0_at: 2026-11-23T03:47:16Z
plan0_scope: []
pilot_for: 2026-11-23T03:55:06Z
pilot_done_for: 2026-11-23T03:55:06Z
pilot_done_tip: 2aebe1efe3748c4eeef401bcb0e529b2ceab122a
pilot_outcome: exception
builder_returned: 2026-11-23T03:55:06Z
reviewed_tip: 2aebe1efe3748c4eeef401bcb0e529b2ceab122a
ptier: normal
ptier_why: claimed M; 109 changed lines; no linked test for plugin/lib/sampo/big.py
accepted_tip: 2aebe1efe3748c4eeef401bcb0e529b2ceab122a
accepted_at: 1795406130.7
lane_stop: merged 2026-11-23T04:13:03Z
verified: strong
---
# A dependency whose merge is already in the integration branch counts as met at brief…
## Raw request
> FIX: a dependency whose merge is already in the integration branch counts as met at brief time (T-6089 was refused while T-6044's merge 0ec3dc293 sat in foreman/build).
> CONTEXT: the user (2026-11-22 21:0x): "try to use haiku for everything instead of sonnet, so we can get more done with the little usage we have left, and for every single failure/possible failure, have automations or something in place so stuff like that doesn't happen again, and cost is saved, and performance, and its faster".
> CONTEXT: failures seen this evening, each needing a lead turn: T-6090 parked on a lanes.py conflict twice, T-5707 and T-6061 parked (lanepilot.py, test_child_launch.py, lanes.py); T-6048 and T-6062 each grew a docs/map line past 2000 chars (test_docs.MapShards red at land); sampo lane recover refused T-6090 "builder's process is alive" after its agent had returned; sampo lane brief refused T-6089 "waits on T-6044: still building" after T-6044's merge 0ec3dc293 was in foreman/build; four builders lost a turn when the harness refused their .fm-scratch/report.md write ("Subagents should return findings as text"); T-6088's local run spent its output budget thinking 3 times and hit the deadline before step 1; sampo task prove refuses a test-only repair of a trunk red.
> DONE-WHEN: brief of a task whose dependency's merge commit is an ancestor of foreman/build goes ahead :: python3 plugin/tests/run.py test_lane_brief -k DependencyMerged
## Interpretation
Reading 1 (chosen): a dependency is met when its own merge commit is already on the integration branch. The brief-time check reads only the dependency's status: lanes.not_ready (lanes.py 4362-4380) lists each of c._deps(b) that is not CLOSED as a wait, and stack_base (lanes.py 4915) counts an open dependency with a lane as 'building' when it has no finished tip. T-6044's merge 0ec3dc293 was on the integration branch while its brief was still open, so T-6089 was refused 'waits on T-6044 (still building)'. The fix: a dependency whose merge is on the integration branch (lanes._merged_in_head at 4199, built on _merged_among at 4064, or a git merge-base --is-ancestor test on the lane's merge sha) is dropped from the waits in not_ready and from the lanes list in stack_base; the big-anchor path (big.unmet, reached near lanes.py 5366) gets the same filter. Reading 2: count a dependency met as soon as its builder returns: ruled out, because a returned lane's work is not on the integration branch until it merges, and the T-5725 stacking rule depends on that.
## Assumptions (confidence)
## Acceptance criteria
- [x] brief of a task whose dependency's merge commit is an ancestor of foreman/build goes ahead — verify with `python3 plugin/tests/run.py test_lane_brief -k DependencyMerged`
## Non-goals
## Approach (options → choice → why)
1) Reuse _merged_in_head and _merged_among (lanes.py 4064, 4199) and one ancestry test beside them, applied in stack_base (4915) and not_ready (4374). fails if: _merged_among reads only the newest 2000 subjects (its docstring), so an older merge is missed and the brief is refused again: the ancestry test on the merge sha covers that. 2) Read the merge sha from the land's lane_merge ledger row and test ancestry only. fails if: rows written before the ledger recorded a sha have none. 3) Close the brief at merge time more reliably. fails if: the close lags, which is the T-6044 case, and the wait logic still reads an open brief. Choice 1 (80%), with option 2 as its fallback inside the same helper. Never let a stubbed Popen's pid reach os.kill/os.killpg; never write real home paths, user names or hosts into tests or commits. 4) Do less: wait for the dependency's close. fails if: briefs sit idle for the whole land after the merge.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: DependencyMerged red on trunk (a stub repo where a dependency's merge commit is an ancestor of the integration branch but its brief is still open: the dependent's brief goes ahead; an unmerged open dependency still refuses with 'waits on')
2. [x] implementation: one ancestry helper beside _merged_in_head (lanes.py 4199), applied in stack_base (4915) and not_ready (4374); no docs/map line
## Resume here
<!-- auto -->
- 2026-11-23T03:54:06Z step 1/2: test-first: DependencyMerged red on trunk (a stub repo where a dependency's merge commit is an ancestor of the integration branch but its brief is still open: the dependent's brief goes ahead; an unmerged open dependency still refuses with 'waits on')
- git: worktree-agent-ab396c69c986a88ac; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/lanes.py, plugin/tests/test_lane_brief.py, plugin/lib/sampo/big.py
## Docs impact
none: no docs or map line changed; the new helper's docstring says what it does.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_brief -k DependencyMerged` → ✗ exit 1 · Ran 3 tests in 4.1s (1 jobs, 16 at a time; slowest: DependencyMerged 1s; cpu 3.8 s) / FAILED (1 classes: test_lane_brief.DependencyMerged) [ran] [tree 632b10592cc4] [world c30dcdb9a4] (2026-11-23T03:48:34Z)
- (step 1) `python3 plugin/tests/run.py test_lane_brief -k DependencyMerged` → ✗ exit 1 · Ran 3 tests in 1.6s (1 jobs, 16 at a time; slowest: DependencyMerged 1s; cpu 1.4 s) / FAILED (1 classes: test_lane_brief.DependencyMerged) [ran] [tree ad064ecceb6b] [world c30dcdb9a4] (2026-11-23T03:48:55Z)
- (step 2) `python3 plugin/tests/run.py test_lane_brief -k DependencyMerged` → exit 0 · Ran 3 tests in 1.9s (1 jobs, 16 at a time; slowest: DependencyMerged 1s; cpu 1.6 s) / OK [ran] [tree 188878c3a529] [world c30dcdb9a4] (2026-11-23T03:49:22Z)
- `python3 plugin/tests/run.py test_lane_brief -k DependencyMerged` → ✗ exit 1 · Ran 3 tests in 5.4s (1 jobs, 16 at a time; slowest: DependencyMerged 1s; cpu 5.0 s) / FAILED (1 classes: test_lane_brief.DependencyMerged) (start tree + this task's tests) [ran] [tree 188878c3a529] [world c30dcdb9a4] (2026-11-23T03:50:29Z)
- `python3 plugin/tests/run.py test_lane_brief -k DependencyMerged` → exit 0 · Ran 3 tests in 1.8s (1 jobs, 16 at a time; slowest: DependencyMerged 1s; cpu 1.6 s) / OK [ran] [tree 188878c3a529] [world c30dcdb9a4] (2026-11-23T03:50:29Z)
- (step 1) `python3 plugin/tests/run.py test_lane_brief -k DependencyMergedBig` → ✗ exit 1 · Ran 1 tests in 3.2s (1 jobs, 16 at a time; slowest: DependencyMergedBig 1s; cpu 1.9 s) / FAILED (1 classes: test_lane_brief.DependencyMergedBig) [ran] [tree d5938e28175a] [world c30dcdb9a4] (2026-11-23T03:52:11Z)
- (step 2) `python3 plugin/tests/run.py test_lane_brief -k DependencyMerged` → exit 0 · Ran 4 tests in 2.8s (2 jobs, 16 at a time; slowest: DependencyMerged 2s, DependencyMergedBig 1s; cpu 3.0 s) / OK [ran] [tree 4d8cf8c4150f] [world c30dcdb9a4] (2026-11-23T03:52:22Z)
- `python3 plugin/tests/run.py test_lane_brief -k DependencyMerged` → ✗ exit 1 · Ran 4 tests in 6.8s (2 jobs, 16 at a time; slowest: DependencyMerged 1s, DependencyMergedBig 1s; cpu 6.8 s) / FAILED (2 classes: test_lane_brief.DependencyMerged, test_lane_brief.DependencyMergedBig) (start tree + this task's tests) [ran] [tree 4d8cf8c4150f] [world c30dcdb9a4] (2026-11-23T03:54:05Z)
- `python3 plugin/tests/run.py test_lane_brief -k DependencyMerged` → exit 0 · Ran 4 tests in 2.7s (2 jobs, 16 at a time; slowest: DependencyMerged 1s, DependencyMergedBig 1s; cpu 2.9 s) / OK [ran] [tree 4d8cf8c4150f] [world c30dcdb9a4] (2026-11-23T03:54:05Z)
- (audit intent) `read _merged_deps, its use in brief_ready, stack_base and big.unmet (the one shared place for brief_ready, builder_brief and wave_state)` → all three dependency-wait paths now treat a merge on HEAD as met; siblings cut from big/<ID> deliberately not [tree 4d8cf8c4150f] (2026-11-23T03:55:29Z)
- (audit edge) `2000-commit window fails closed; an open dependency with no merge still waits` → DependencyMerged and DependencyMergedBig red-first then green [tree 4d8cf8c4150f] (2026-11-23T03:55:29Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_brief -k DependencyMerged` → exit 0 · Ran 4 tests in 2.6s (2 jobs, 16 at a time; slowest: DependencyMerged 1s, DependencyMergedBig 1s; cpu 2.8 s) / OK [ran] [tree d32eb13be158] [world c30dcdb9a4] (2026-11-23T04:13:24Z)
- (step 1) `python3 plugin/tests/run.py test_lane_brief -k DependencyMergedBig` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 16 at a time; slowest: DependencyMergedBig 1s; cpu 1.7 s) / OK [ran] [tree d32eb13be158] [world c30dcdb9a4] (2026-11-23T04:13:24Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2aebe1efe)` → as recorded before the merge, after lane tip 2aebe1efe [tree d32eb13be158] (2026-11-23T04:13:24Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2aebe1efe)` → as recorded before the merge, after lane tip 2aebe1efe [tree d32eb13be158] (2026-11-23T04:13:24Z)
## Log
- 2026-11-23T03:02:05Z created
- 2026-11-23T03:47:03Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6105.builder.md
- 2026-11-23T03:47:16Z focused
- 2026-11-23T03:47:16Z predicted from its closes: 42 min, 1 attempt(s)
- 2026-11-23T03:50:52Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-23T03:50:52Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T03:55:07Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-23T03:55:07Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T04:13:03Z merged worktree-agent-ab396c69c986a88ac in merge train
- 2026-11-23T04:13:38Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T04:13:44Z done
- 2026-11-23T04:13:44Z land: close commit pending
- 2026-11-23T04:32:55Z committed e7b9eaed9 (1 file)
- 2026-11-23T04:32:56Z land: close committed
- 2026-11-23T04:32:57Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ab396c69c986a88ac
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6103 [FIX M, active, 2 steps] A builder returns a lane that would pass the land's repo-shape gate: its finish check…
- T-6104 [FIX M, planned, 2 steps] Sampo lane recover counts a returned Claude builder as alive: record the agent's stop…
- T-6107 [FIX M, done, 2 steps] A local builder run whose model spends its whole output budget thinking (no text) twice… — lesson: A per-call retry that answers one empty …
- decision 2026-11-13: T-4491 (two lane checks at once by default) is held out of the trains: on 2026-11-12 two concurrent checks under the 8-core cap each ran past their …
- the similar finished task took 2 steps
- start here (files T-6107 touched): plugin/tests/test_localruns.py, plugin/lib/sampo/smith.py
## Close fields
CHANGELOG: A task whose dependency's merge is already on the integration branch is briefed, not refused as waiting on that dependency (T-6105).
TITLE: A dependency merged on the integration branch is met at brief time (T-6105)
LESSON: A dependency is met by its merge being on the integration branch, not by its brief's status: the close lags the merge.
NUMBERS: none: a brief-time refusal fix, no rate measured.
DOCS: none: no docs or map line changed; the new helper's docstring says what it does.
WHY-NOT-CAUGHT: the waits tests only ever had an unmerged dependency, so a merged-but-open one was never exercised; DependencyMerged now covers it.
LENSES: cost: one git log per task with an open dependency × ~100 agents; error: no match means still refused, fails closed; races: none new; test: test_a_building_dependency_merged_on_head_lets_the_brief_go_ahead fails without the change; input: HEAD commit subjects, dependency ids regex-escaped, no paths.
## Measurements
none: a brief-time refusal fix, no rate measured.
## Why not caught
the waits tests only ever had an unmerged dependency, so a merged-but-open one was never exercised; DependencyMerged now covers it.
## Lessons
- A dependency is met by its merge being on the integration branch, not by its brief's status: the close lags the merge.
## Plan gaps
- failed first: step 1 test-first: DependencyMerged red on trunk (a stub repo where a dependency's merge commit is an ance…
## Files touched
- plugin/tests/test_lane_brief.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/big.py
