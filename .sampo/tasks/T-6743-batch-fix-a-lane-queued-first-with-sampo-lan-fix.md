---
id: T-6743
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/tests/test_train.py, plugin/tests/test_lanes.py, plugin/tests/test_lane_land.py, plugin/tests/test_land_merged.py, plugin/tests/test_audit.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:54Z
updated: 2026-12-03T06:09:13Z
asked: derived
batch: [T-4303, T-4341, T-4355, T-4421, T-4578, T-5690, T-6212, T-6377]
inferred_deps: [T-5715]
inferred_why: T-5715: named in its request
lane_branch: foreman/T-6743
base: 02223391172691a67d9c4d6718018bc9361c626a
base_tree: 5c9610a6468b037080265699e02d108dfa09beea
predict_minutes: 36
predict_attempts: 1
plan0_at: 2026-12-02T02:35:28Z
plan0_scope: [plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/tests/test_train.py, plugin/tests/test_lanes.py, plugin/tests/test_lane_land.py, plugin/tests/test_land_merged.py]
builder_model: haiku
recoveries: [run_unfinished@2026-12-02T03:35:54Z, run_unfinished@2026-12-02T17:14:46Z]
run_kept: ~/.claude/foreman.lanes/T-6743
review_tree: 8cdaa44f390d
changes_asked: a9f71cf65827832c5
changes_asked_at: 2026-12-02T03:49:45Z
changes_asked_tree: 8cdaa44f390d
resume_model: sonnet
builder: 2026-12-03T06:09:13Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Batch: FIX: a lane queued first with sampo lan…; FIX: a lane merged at one tip and then …; FIX: sampo check --affected …
## Raw request
> T-4303: FIX: a lane queued first with sampo lane accept is forgotten when the land restarts on new code ('Restarting on new code: a train merged changes to Sampo's modules'): T-4288 was accepted and 'queued first in the running land', the land restarted after its first train, and the next train held seven other lanes and not T-4288; accepting it again queued it. The queue of accepted lanes must survive the land's restart (measured 2026-11-11, land.log lines 289-292).
> T-4341: FIX: a lane merged at one tip and then given a review-fix commit is reported by the land only as 'left for a hand close: its audits predate the lane tip SHA: review it again'. Nothing says the lane's newest commit is not in the build branch, so the fixes of T-4221 (e630d3818) and T-4239 (11d3c90b4) sat unmerged for hours while both read as merged (2026-11-11; found only by asking git merge-base for each lane). Done when the land, lane list and the task's next action say 'N commit(s) on the lane are not merged' whenever a merged lane's tip is ahead of the build branch, and a hand close of such a task is refused with that line.
> T-4355: FIX: sampo check --affected in a lane whose work is merge commits says 'No tests linked to the 0 changed file(s)' and exits 0 in two seconds (T-4353, 2026-11-11: a lane that merged three branches, 1,700 changed lines against main). A lane check that ran nothing reads as a green lane check: accept recorded it and the land took the lane. The changed files of a lane are its diff against the build head (git diff BASE...tip), whatever kind of commit brought them; and a check that selected nothing in a lane with a non-empty diff must say so and not exit 0
> T-4421: FIX: a task focused after its lane's commit records base_tree at the tip, so sampo check --affected finds no changed file and runs only the four held classes (T-4416: two 'green' hand checks in 59 s and 15 s that tested nothing of the change); the check should say 'no changed file since the base' instead of passing, and accept should refuse a clean run whose selection is only the held classes when the lane's diff against the trunk is not empty
> T-4578: FIX: a repo-shape red from a module outside the four held classes (test_rename_scan, test_fast_equiv, other test_docs classes) can be cleared by a later clean hold run that never ran that module, and the other shape modules are skipped when the check child restarts (reviewer of T-4563, train.py; as on the trunk before); also the shape stage and long check test the lane's working tree, not the tip commit
> T-5690: sampo audit prep on a merged lane diffs from the task's stale base (base: field), so T-4265's and T-4278's review briefs carried 182k-line diffs of other tasks' work; reviewers had to pick the task's hunks by hand. Fix: for a merged lane, diff the lane's own commits (the merge commit's second parent against its first, or git diff merge-base..tip restricted to the lane's commits), and say the range in the brief
> T-6212: The land never closes a lane whose tip is already on trunk (merged by a stacked lane): T-5715's tip da1d67e40 is on foreman/build, the task stays active, and --first says 'still building' (train._first_state); a lane whose tip is an ancestor of main should be closed by the land's close path
> T-6377: FIX: the land answers '--first T-6313: merged already' for a lane whose branch gained a commit after its landed merge (a8e742ccd on T-6313's branch, accepted at 10:15Z), so a post-landing fix on the same lane never lands and nothing says so. A lane with commits beyond its landed tip must train again (or the accept must refuse and say to open a follow-up task)
## Interpretation
Reading 1: do T-4303, T-4341, T-4355, T-4421, T-4578, T-5690, T-6212, T-6377 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6743. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4303 a restarted accept picks up the lane again — verify with `python3 plugin/tests/run.py test_train -k AcceptRestart`
- [ ] T-4341 the review-fix tip is the one the lane lands — verify with `python3 plugin/tests/run.py test_lanes -k ReviewFixTip`
- [ ] T-4355 check --affected covers both parents of a merge commit — verify with `python3 plugin/tests/run.py test_train -k MergeCommitAffected`
- [ ] T-4421 the base tree is read at focus time — verify with `python3 plugin/tests/run.py test_lanes -k BaseTreeAtFocus`
- [ ] T-4578 a repo-shape hold blocks only a changed shape — verify with `python3 plugin/tests/run.py test_lanes -k ShapeHold`
- [ ] T-5690 audit prep uses the lane base — verify with `python3 plugin/tests/run.py test_audit -k PrepBase`
- [ ] T-6212 a lane tip that is an ancestor of main is refused — verify with `python3 plugin/tests/run.py test_lane_land -k AncestorTip`
- [ ] T-6377 a post-landing commit failure does not undo the merge — verify with `python3 plugin/tests/run.py test_land_merged -k PostLanding`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: one fix per member in the module that owns it, test-first in the module that covers it: test_train for the accept restart (T-4303), the check --affected merge commits (T-4355) and the post-landing commit (T-6377); test_lanes for the review-fix tip (T-4341) and the repo-shape hold (T-4578); test_audit for the audit prep base (T-5690); test_land for the lane tip ancestor check (T-6212); test_lanes or test_base for the base tree at focus (T-4421). Likely outcome: eight small fixes spread over train.py, lanes.py and the audit code. 2) Rewrite the land path as one state machine. Fails if: it changes the order every landed lane depends on and a bisect or requeue breaks. 3) Do less: fix the land-path members (T-4303, T-6212, T-6377) now and leave the audit and repo-shape members to their own task. Fails if: the audit prep base keeps pointing at the wrong commit. Choice 1 (72%): each member is one function with its own test class, so a red member cannot hide another.
## Risks and rollback
train.py decides which lane lands and in what order: a wrong accept or ancestor check lands a lane on a stale base or drops it. The post-landing commit runs after a merge, so a failure there must not undo the merge. The repo-shape hold must not block a plain repo. Rollback: revert the batch's merge commit.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, CHANGELOG.md, plugin/tests/test_lane_train.py; past FIXes T-5906, T-5907, T-6332, T-6548, T-6559.
## Execution prompt
## Steps
1. [x] Write the failing class for each member first, in the module named for it, and run only that class with -k
2. [x] Fix the land-path members (T-4303, T-6212, T-6377) in plugin/lib/sampo/train.py and the land code
3. [x] Fix the lane members (T-4341, T-4421, T-4578) in plugin/lib/sampo/lanes.py, then the audit prep base (T-5690) and the merge-commit check (T-4355)
4. [x] Run the eight criterion commands once together
## Resume here
<!-- auto -->
- 2026-12-02T03:48:47Z steps 4/4 done
- git: foreman/T-6743; 10 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_accept_shape.py, plugin/tests/test_audit.py, plugin/tests/test_land_merged.py, plugin/tests/test_lane_land.py, plugin/tests/test_lanes.py, plugin/tests/test_train.py
## Docs impact
## Verification evidence
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_train -k AcceptRestart 2>&1 | tail -60` → ✗ exit 1 · Ran 1 tests in 8.6s (1 jobs, 14 at a time; slowest: AcceptRestart 2s; cpu 2.3 s) / FAILED (1 classes: test_train.AcceptRestart) [ran] [tree d32bb5548945] [world c30dcdb9a4] (2026-12-02T02:39:27Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_train -k AcceptRestart 2>&1 | tail -40` → ✗ exit 1 · Ran 1 tests in 7.1s (1 jobs, 14 at a time; slowest: AcceptRestart 2s; cpu 2.3 s) / FAILED (1 classes: test_train.AcceptRestart) [ran] [tree dc81aa9f5647] [world c30dcdb9a4] (2026-12-02T02:39:40Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_train -k AcceptRestart 2>&1 | tail -30` → ✗ exit 1 · Ran 1 tests in 31.5s (1 jobs, 14 at a time; slowest: AcceptRestart 15s; cpu 7.3 s) / FAILED (1 classes: test_train.AcceptRestart) [ran] [tree 3f7d1af288c7] [world c30dcdb9a4] (2026-12-02T02:40:19Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_train -k AcceptRestart 2>&1 | grep -v "^sampo" | tail -25` → ✗ exit 1 · Ran 1 tests in 14.1s (1 jobs, 14 at a time; slowest: AcceptRestart 5s; cpu 3.1 s) / FAILED (1 classes: test_train.AcceptRestart) [ran] [tree a1310e1c8c58] [world c30dcdb9a4] (2026-12-02T02:40:55Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_train -k AcceptRestart 2>&1 | tail -22` → ✗ exit 1 · Ran 1 tests in 13.4s (1 jobs, 14 at a time; slowest: AcceptRestart 6s; cpu 4.0 s) / FAILED (1 classes: test_train.AcceptRestart) [ran] [tree 69860dc7dd24] [world c30dcdb9a4] (2026-12-02T02:41:57Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_train -k AcceptRestart 2>&1 | grep -v "^sampo" | tail -25` → ✗ exit 1 · Ran 1 tests in 43.3s (1 jobs, 14 at a time; slowest: AcceptRestart 22s; cpu 9.7 s) / FAILED (1 classes: test_train.AcceptRestart) [ran] [tree 1a9b2fc3af2a] [world c30dcdb9a4] (2026-12-02T02:44:00Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_train -k AcceptRestart 2>&1 | tail -25` → exit 0 · Ran 1 tests in 19.2s (1 jobs, 14 at a time; slowest: AcceptRestart 17s; cpu 9.9 s) / OK [ran] [tree c22c92f29ed4] [world c30dcdb9a4] (2026-12-02T02:45:23Z)
- (step 2) `timeout 900 python3 plugin/tests/run.py test_train -k AcceptRestart 2>&1 | tail -25` → exit 0 · Ran 1 tests in 19.2s (1 jobs, 14 at a time; slowest: AcceptRestart 17s; cpu 9.9 s) / OK [ran] [tree c22c92f29ed4] [world c30dcdb9a4] (2026-12-02T02:45:23Z)
- (ac 7) `timeout 900 python3 plugin/tests/run.py test_lane_land -k AncestorTip 2>&1 | tail -15` → exit 0 · Ran 1 tests in 7.8s (1 jobs, 14 at a time; slowest: AncestorTip 5s; cpu 3.1 s) / OK [ran] [tree 5ffb703837ef] [world c30dcdb9a4] (2026-12-02T02:47:36Z)
- (step 3) `timeout 900 python3 plugin/tests/run.py test_lane_land -k AncestorTip 2>&1 | tail -15` → exit 0 · Ran 1 tests in 7.8s (1 jobs, 14 at a time; slowest: AncestorTip 5s; cpu 3.1 s) / OK [ran] [tree 5ffb703837ef] [world c30dcdb9a4] (2026-12-02T02:47:36Z)
- (ac 4) `timeout 900 python3 plugin/tests/run.py test_lanes -k BaseTreeAtFocus 2>&1 | tail -15` → exit 0 · Ran 1 tests in 3.0s (1 jobs, 14 at a time; slowest: BaseTreeAtFocus 1s; cpu 2.1 s) / OK [ran] [tree bb93c4e8b8db] [world c30dcdb9a4] (2026-12-02T03:05:18Z)
- (step 4) `timeout 900 python3 plugin/tests/run.py test_lanes -k BaseTreeAtFocus 2>&1 | tail -15` → exit 0 · Ran 1 tests in 3.0s (1 jobs, 14 at a time; slowest: BaseTreeAtFocus 1s; cpu 2.1 s) / OK [ran] [tree bb93c4e8b8db] [world c30dcdb9a4] (2026-12-02T03:05:18Z)
- (step 1) `red on the reverted lib: python3 plugin/tests/run.py -k for each of the eight classes, all fail` → all 8 red on the reverted lib; output in ~/.cache/fm-red-results.txt [tree 59645b1b6ffa] (2026-12-02T03:27:09Z)
- (ac 3) `timeout 900 python3 plugin/tests/run.py test_train -k MergeCommitAffected 2>&1 | tail -12` → exit 0 · Ran 2 tests in 4.8s (1 jobs, 14 at a time; slowest: MergeCommitAffected 3s; cpu 2.7 s) / OK [ran] [tree 8cdaa44f390d] [world c30dcdb9a4] (2026-12-02T03:28:16Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k AcceptRestart` → exit 0 · Ran 1 tests in 16.8s (1 jobs, 14 at a time; slowest: AcceptRestart 14s; cpu 9.7 s) / OK [ran] [tree 8cdaa44f390d] [world c30dcdb9a4] (2026-12-02T03:36:37Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k ReviewFixTip` → exit 0 · Ran 1 tests in 2.8s (1 jobs, 14 at a time; slowest: ReviewFixTip 1s; cpu 1.8 s) / OK [ran] [tree 8cdaa44f390d] [world c30dcdb9a4] (2026-12-02T03:36:43Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k MergeCommitAffected` → exit 0 · Ran 2 tests in 4.9s (1 jobs, 14 at a time; slowest: MergeCommitAffected 3s; cpu 2.6 s) / OK [ran] [tree 8cdaa44f390d] [world c30dcdb9a4] (2026-12-02T03:36:50Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k BaseTreeAtFocus` → exit 0 · Ran 1 tests in 3.2s (1 jobs, 14 at a time; slowest: BaseTreeAtFocus 1s; cpu 1.9 s) / OK [ran] [tree 8cdaa44f390d] [world c30dcdb9a4] (2026-12-02T03:36:56Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes -k ShapeHold` → exit 0 · Ran 2 tests in 3.0s (1 jobs, 14 at a time; slowest: ShapeHold 1s; cpu 1.8 s) / OK [ran] [tree 8cdaa44f390d] [world c30dcdb9a4] (2026-12-02T03:37:01Z)
- (ac 6) `python3 plugin/tests/run.py test_audit -k PrepBase` → exit 0 · Ran 1 tests in 3.4s (1 jobs, 14 at a time; slowest: MergedLanePrepBase 2s; cpu 2.0 s) / OK [ran] [tree 8cdaa44f390d] [world c30dcdb9a4] (2026-12-02T03:37:08Z)
- (ac 7) `python3 plugin/tests/run.py test_lane_land -k AncestorTip` → exit 0 · Ran 1 tests in 7.0s (1 jobs, 14 at a time; slowest: AncestorTip 5s; cpu 3.0 s) / OK [ran] [tree 8cdaa44f390d] [world c30dcdb9a4] (2026-12-02T03:37:16Z)
- (ac 8) `python3 plugin/tests/run.py test_land_merged -k PostLanding` → exit 0 · Ran 25 tests in 150.2s (1 jobs, 14 at a time; slowest: PostLanding 148s; cpu 60.9 s) / OK [ran] [tree 8cdaa44f390d] [world c30dcdb9a4] (2026-12-02T03:39:49Z)
- `python3 plugin/tests/run.py -k AcceptRestart -k ReviewFixTip -k MergeCommitAffected -k BaseTreeAtFocus -k ShapeHold -k PrepBase -k AncestorTip -k PostLanding` → ✗ exit 1 · not run class: test_train.MergeCommitAffected / not run class: test_lanes.BaseTreeAtFocus (start tree + this task's tests) [ran] [tree 8cdaa44f390d] [world c30dcdb9a4] (2026-12-02T03:44:59Z)
- `python3 plugin/tests/run.py -k AcceptRestart -k ReviewFixTip -k MergeCommitAffected -k BaseTreeAtFocus -k ShapeHold -k PrepBase -k AncestorTip -k PostLanding` → exit 0 · Ran 34 tests in 177.5s (8 jobs, 14 at a time; slowest: PostLanding 98s, AcceptRestart 14s, AncestorTip 5s; cpu 74.0 s; waited 174 s of 178 s wall for a slot (98%), 838 s summed over jobs; left free slots to others: a priority run 9 s of 178 s wall) / OK [ran] [tree 8cdaa44f390d] [world c30dcdb9a4] (2026-12-02T03:44:59Z)
- (ac 3) `timeout 600 python3 plugin/tests/run.py test_train -k MergeCommitAffected 2>&1 | tail -30` → ✗ exit 1 · Ran 3 tests in 8.5s (1 jobs, 14 at a time; slowest: MergeCommitAffected 3s; cpu 3.2 s) / FAILED (1 classes: test_train.MergeCommitAffected) [ran] [tree 2344ce5cbcf5] [world c30dcdb9a4] (2026-12-02T03:50:12Z)
## Log
- 2026-11-26T01:50:54Z created
- 2026-12-01T03:31:09Z set scope=['plugin/lib/sampo/train.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_train.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_lane_land.py', 'plugin/tests/test_land_merged.py']
- 2026-12-02T02:35:16Z lane: ~/.claude/foreman.lanes/T-6743 on foreman/T-6743
- 2026-12-02T02:35:28Z focused
- 2026-12-02T02:35:28Z predicted from its closes: 36 min, 1 attempt(s)
- 2026-12-02T02:35:58Z focused
- 2026-12-02T03:04:57Z set scope=['plugin/lib/sampo/train.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_train.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_lane_land.py', 'plugin/tests/test_land_merged.py', 'plugin/tests/test_audit.py']
- 2026-12-02T03:05:00Z scope widened: cli.py focus start (T-4421), core.py helper, test_audit.py (T-5690) — each member's own file
- 2026-12-02T03:05:21Z hypothesis: focus recorded the tip's working tree as base_tree when base was unset; fixed (BaseTreeAtFocus green). Next: check message for no changed file since the base
- 2026-12-02T03:07:39Z hypothesis: T-4355 — _trunk_taken_base took a lane's own branch merge as the trunk point (base = side tip, 0 changed); fixed + zero-selection check now exits 1 on a non-empty diff
- 2026-12-02T03:15:29Z hypothesis: a lane audited from its own clean folder at its tip, merged into trunk, should name the merged range (T-5690); the header test is the probe
- 2026-12-03T06:06:48Z lane removed: ~/.claude/foreman.lanes/T-6743 (branch foreman/T-6743 kept: not merged)
- 2026-12-03T06:09:13Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6743.builder.md
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6659 [FIX L, blocked, 9 steps] Batch: An active task's focus dropped without …; Merge train probes run each lane on the…; T-4487 follow-ups: a securit… — lesson: a fix…
- T-8316 [FIX M, done, 8 steps] Batch: FIX: test_bench_hooks HotPathImports fa…; A task finished inside its lane commits…; Lane gates measure a task's … — lesson: a fast-f…
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_land_merged.py, plugin/tests/test_lane_land.py, plugin/tests/test_lanes.py, plugin/tests/test_train.py; re-ground the plan against them before editing
