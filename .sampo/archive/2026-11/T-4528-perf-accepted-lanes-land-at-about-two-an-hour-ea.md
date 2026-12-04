---
id: T-4528
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-12T22:58:09Z
updated: 2026-11-14T01:03:56Z
builder_model: haiku
base: dce73a46e89fd50405dac29c46bc29cf93ba0727
base_tree: 5a3d36af89d62498e41b7ea8958518caec456953
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-12T23:45:08Z
plan0_scope: []
group: affected check cost and deadlines
builder_returned: 2026-11-13T00:17:39Z
lane_stop: merged 2026-11-13T03:13:58Z
lane_verified: a9fda4d30babf7ab740c3c736b23da9cf9089984
verified: strong
unproven: [docs, perf-typed]
---
# PERF: accepted lanes land at about two an hour: each lane's own affected check runs…
## Raw request
> PERF: accepted lanes land at about two an hour: each lane's own affected check runs alone and in turn (26 to 30 min each on 2026-11-12 with the session capped at 8 cores; five queued, six more cut off twice at their deadline), and the train then runs its gate again. Check waiting lanes as one candidate (the union of their changes merged on trunk, one affected run, bisect on red as the train does) so N lanes cost one run, and scale a check's deadline by the CPU share it actually got (cgroup cpu.stat throttled time), not wall time
## Interpretation
Reading 1 (taken): on 2026-11-12 accepted lanes landed at about two an hour or not at all: each lane's own affected check runs alone, in turn (T-4416), 26 to 45 minutes each for any change to hooks.py or smith.py because nearly the whole suite is linked; seven lanes waited their turn and the land's train then runs its gate again. The checks answer the same question on nearly the same tests, so lanes that wait together can be checked together, as the train already does at merge time. The deadline half of the capture (CPU cap) is T-4531 and is not part of this task. Reading 2 (ruled out): drop the per-lane check and rely on the train's gate: T-4286 added it because a red lane found only at the train costs a bisect of full gate runs.
A complete version has: batching only when lanes actually wait; one run for the batch; a fallback that still names the red lane; conflicting members handled; results written per member at its tip; a tip that moved discards only that member; no weaker meaning of green; tests on the grouping without running the suite.
## Assumptions (confidence)
## Acceptance criteria
- [x] when a lane's accept check takes its turn and other accepted lanes are waiting their turn, they are checked as one candidate (their branches merged on a scratch copy of trunk, one affected run over the union of their changes); green marks every member green and queues them all, so N waiting lanes cost one run — verify with `python3 plugin/tests/run.py test_accept_batch`
- [x] a red or cut-off batch falls back to each member's own check in turn (so a red lane is named and the others still land), and a member that conflicts with the others is left out of the batch and checked alone — verify with `python3 plugin/tests/run.py test_accept_batch -k fallback`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: the turn-taker batches the waiting lanes into one candidate with the train's own merge and bisect helpers, and falls back to single checks on red. likely outcome: N waiting lanes cost one run plus the train's gate; fails if: lanes conflict often (then they are checked alone, as today) or a red batch is common (then cost is one extra run).
2. Do less: keep single checks and only raise how many run at once when the cgroup has spare CPU. likely outcome: no gain under a cap, which is when it hurts; fails if: the machine is the limit, as on 2026-11-12.
3. Narrow the affected set: a lane's check runs only tests linked to its changed symbols, not its changed files. likely outcome: a hooks.py edit runs tens of modules, not hundreds; fails if: symbol links miss an indirect break, which the train's full gate would catch later at the cost of a bisect.
Choice 1 (80%): it removes the N-fold cost without changing what green means; option 3 is a larger gain with a correctness risk and is captured for its own task.
## Risks and rollback
Blast radius (sampo graph blast): co-changes CHANGELOG.md, plugin/lib/fmcli.py, plugin/lib/fmgenesis.py, plugin/lib/sampo/cli.py, docs/map/files-lib-3.md; past FIXes T-2430, T-2439, T-2449, T-2474, T-2482.
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_accept_batch.py on the grouping and outcome functions (given the waiting lanes and a stand-in runner: one run for three clean lanes; red batch -> three single runs; a conflicting member checked alone; a single waiting lane behaves as today)
2. [x] in train.py around _check_turn and _accept_check_child: the process that takes the turn gathers the lanes whose check_state is waiting at their current tips, builds the candidate the way the land's train does (reuse its merge and bisect helpers), runs one affected check there, and writes each member's result; the waiting members' own processes see their result on taking the turn and skip their run; no change to what a green check means (the same repo-shape classes held)
3. [x] docs map line and MASTER.md lanes row; NUMBERS: lanes per hour before (about two) and the expected after
## Resume here
<!-- auto -->
- 2026-11-12T23:50:07Z step 2/3: in train.py around _check_turn and _accept_check_child: the process that takes the turn gathers the lanes whose check_state is waiting at their current tips, builds the candidate the way the land's train does (reuse its merge and bisect helpers), runs one affected check there, and writes each member's result; the waiting members' own processes see their result on taking the turn and skip their run; no change to what a green check means (the same repo-shape classes held)
- git: worktree-agent-a0c9f4f3e1976476c; 2 uncommitted: plugin/lib/sampo/train.py, plugin/tests/test_accept_batch.py
- touched since last checkpoint: plugin/tests/test_accept_batch.py, plugin/lib/sampo/train.py
## Docs impact
docs/map/files-lib-4.md (accept_batch), MASTER.md (lanes row)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_accept_batch -k fallback` → exit 0 · Ran 4 tests in 3.6s (1 jobs, 8 at a time; slowest: Fallback 3s; cpu 2.2 s) / OK [ran] [tree a33ca2c144a8] [world c30dcdb9a4] (2026-11-12T23:53:26Z)
- (step 3) `python3 plugin/tests/run.py test_docs -k MapShards` → exit 0 · Ran 4 tests in 1.4s (1 jobs, 8 at a time; slowest: MapShards 0s; cpu 0.7 s) / OK [ran] [tree a33ca2c144a8] [world c30dcdb9a4] (2026-11-12T23:55:40Z)
- (audit intent) `read _batch_peers, _batch_check and the change to _accept_check_child against seven lanes each waiting a 26 to 45 minute run` → the turn-taker merges up to seven waiting lanes with itself on a scratch worktree of trunk and runs one affected check; green marks and queues every member, whose own process then runs nothing [tree a33ca2c144a8] (2026-11-12T23:58:12Z)
- (audit edge) `read the paths for a conflict, a red or cut-off batch, a moved tip and a batch that cannot be built` → a conflicting peer is left out, the taker conflicting means no batch; red or cut off marks each member solo so its own check names the red lane; a member whose tip moved is not marked; any build failure falls through to the lane's own check [tree a33ca2c144a8] (2026-11-12T23:58:12Z)
- (audit adversary) `asked whether a batch can mark a lane green that its own check would fail, or leave state behind` → green means the affected run over the merged union passed, which is what the train's gate also tests; the scratch tree is removed in a finally; no live batch has run yet, captured to measure [tree a33ca2c144a8] (2026-11-12T23:58:13Z)
- (step 2) `python3 plugin/tests/run.py test_accept_batch` → exit 0 · Ran 13 tests in 324.2s (3 jobs, 8 at a time; slowest: Grouping 8s, Fallback 3s, Outcome 0s; cpu 11.1 s; waited 527 s for a slot) / OK [ran] [tree a33ca2c144a8] [world c30dcdb9a4] (2026-11-12T23:58:53Z)
- (step 2) `python3 plugin/tests/run.py test_accept_batch` → exit 0 · Ran 13 tests in 786.0s (10 jobs, 8 at a time; slowest: Grouping.test_the_batch_is_capped 6s, Fallback 5s, Grouping.test_three_waiting_lanes_are_checked_as_one_candidate_in_one_run 2s; cpu 14.2 s; wait [ran] [tree a33ca2c144a8] [world c30dcdb9a4] (2026-11-13T00:08:48Z)
- (step 3) `python3 plugin/tests/run.py test_accept_check test_accept_harness` → ✗ exit 124 · not run class: test_accept_check.Review.test_the_builder_brief_tells_the_builder_to_hold_the_classes / run.py: stopped at its deadline [ran] [tree a33ca2c144a8] [world c30dcdb9a4] (2026-11-13T00:17:28Z)
- (step 3) `python3 plugin/tests/run.py test_docs -k MapShards` → exit 0 · Ran 4 tests in 1.5s (1 jobs, 8 at a time; slowest: MapShards 0s; cpu 0.8 s) / OK [ran] [tree a33ca2c144a8] [world c30dcdb9a4] (2026-11-13T00:17:36Z)
- (ac 1) `python3 plugin/tests/run.py test_accept_batch` → exit 0 · Ran 0 tests in 2.1s (0 jobs, 8 at a time; slowest: ; cpu 1.8 s); 13 more green in the cache / OK [ran] [tree 01136fdfd010] [world c30dcdb9a4] (2026-11-14T01:03:30Z)
- (ac 2) `python3 plugin/tests/run.py test_accept_batch -k fallback` → exit 0 · Ran 4 tests in 2.6s (1 jobs, 8 at a time; slowest: Fallback 2s; cpu 2.1 s) / OK [ran] [tree 01136fdfd010] [world c30dcdb9a4] (2026-11-14T01:03:30Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7476b5165)` → as recorded before the merge, after lane tip 7476b5165 [tree 01136fdfd010] (2026-11-14T01:03:30Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7476b5165)` → as recorded before the merge, after lane tip 7476b5165 [tree 01136fdfd010] (2026-11-14T01:03:30Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7476b5165)` → as recorded before the merge, after lane tip 7476b5165 [tree 01136fdfd010] (2026-11-14T01:03:30Z)
## Log
- 2026-11-12T22:58:09Z created
- 2026-11-12T23:25:36Z cause found 2026-11-12: a check's run deadline is scaled by load_factor (load average against all 16 CPUs), but this session's cgroup is capped at 8 cores (cpu.max 800000 100000), so the suite gets half the CPU the deadline assumes and nearly-whole-suite affected runs (any change to hooks.py or smith.py) are cut off twice; T-4510, T-4493, T-4507, T-4222, T-4449, T-4289, T-4202, T-4491, T-4492, T-4417 all held this way. Fix first: CPU count and the deadline's scale read the cgroup's cpu.max (and its throttled time), then the batched check
- 2026-11-12T23:44:39Z planned: it has criteria and steps
- 2026-11-12T23:44:42Z set status=planned
- 2026-11-12T23:44:47Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4528.builder.md
- 2026-11-12T23:45:08Z focused
- 2026-11-12T23:45:08Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-12T23:57:53Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-12T23:58:14Z check started on 7476b5165 (pid 3671533, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4528.log)
- 2026-11-12T23:58:14Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-13T03:13:58Z merged worktree-agent-a0c9f4f3e1976476c in merge train
- 2026-11-13T03:22:48Z verified: the full suite is green on 108dca468, which contains a9fda4d30
- 2026-11-14T01:03:45Z done
- 2026-11-14T01:03:49Z committed 7f979ad8f (1 file)
- 2026-11-14T01:03:56Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a0c9f4f3e1976476c
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3757 [FIX M, done, 4 steps] Performance stays fixed: a CPU regression gate on every merge. The user asked why CPU is… — lesson: A fix that cuts a cost stays fixed only…
- T-4252 [FIX M, done, 3 steps] A lane a train drops (its merge turns the gate red, or bisection blames it) says nothing… — lesson: A progress line belongs where the event…
- T-4266 [PERFORMANCE XL, planned, 4 steps] Tests cost what changed: one class runs once per input set, a red run leaves a record (programme 1, milestone 3)
- decision 2026-11-06: Post-merge suite back on (supersedes the pause): a close runs only its criteria and affected tests, not the full suite, so the post-merge run is the…
- similar finished tasks took 3–4 steps
## Close fields
CHANGELOG: Accepted lanes waiting on their check are checked as one candidate on a scratch copy of the trunk, so N lanes cost one affected run, with a fallback to each lane's own check when the batch is red or cut off (T-4528)
TITLE: Batch the accept checks of waiting lanes into one run (T-4528)
LESSON: a serial queue of near-identical checks is one run when the members can be merged; the batch falls back to the per-member path so a miss costs one extra run.
NUMBERS: 2026-11-12 before: about two lanes an hour or none, seven waiting; after: not yet measured, no live batch has run.
DOCS: docs/map/files-lib-4.md (accept_batch), MASTER.md (lanes row)
## Measurements
2026-11-12 before: about two lanes an hour or none, seven waiting; after: not yet measured, no live batch has run.
## Lessons
- a serial queue of near-identical checks is one run when the members can be merged; the batch falls back to the per-member path so a miss costs one extra run.
## Files touched
- plugin/tests/test_accept_batch.py
- plugin/lib/sampo/train.py
- docs/map/files-lib-4.md
- MASTER.md
