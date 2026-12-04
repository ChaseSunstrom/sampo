---
id: T-6103
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-23T03:02:05Z
updated: 2026-11-23T04:33:11Z
asked: verbatim
builder_model: haiku
base: 017486b794e4bd9fa85092ac316edddd6c94d6c1
base_tree: 2bc0b2a8df9d11e280b6960c767e510f984f3b58
predict_minutes: 42
predict_attempts: 1
plan0_at: 2026-11-23T03:47:14Z
plan0_scope: []
builder_returned: 2026-11-23T03:53:58Z
pilot_for: 2026-11-23T03:53:58Z
pilot_done_for: 2026-11-23T03:53:58Z
pilot_done_tip: deb23c597acfad41b41a2960e3955f1be7d04cba
pilot_outcome: exception
reviewed_tip: deb23c597acfad41b41a2960e3955f1be7d04cba
ptier: normal
ptier_why: claimed M; 144 changed lines
accepted_tip: deb23c597acfad41b41a2960e3955f1be7d04cba
accepted_at: 1795406094.8
lane_stop: merged 2026-11-23T04:01:38Z
verified: strong
---
# A builder returns a lane that would pass the land's repo-shape gate: its finish check…
## Raw request
> FIX!: A builder returns a lane that would pass the land's repo-shape gate: its finish check runs test_docs.MapShards and test_left_out on a merge with current trunk (sampo lane precheck), and the map writer splits a bullet that would pass 2000 characters into its own new bullet itself (T-6048 and T-6062 both hit it).
> CONTEXT: the user (2026-11-22 21:0x): "try to use haiku for everything instead of sonnet, so we can get more done with the little usage we have left, and for every single failure/possible failure, have automations or something in place so stuff like that doesn't happen again, and cost is saved, and performance, and its faster".
> CONTEXT: failures seen this evening, each needing a lead turn: T-6090 parked on a lanes.py conflict twice, T-5707 and T-6061 parked (lanepilot.py, test_child_launch.py, lanes.py); T-6048 and T-6062 each grew a docs/map line past 2000 chars (test_docs.MapShards red at land); sampo lane recover refused T-6090 "builder's process is alive" after its agent had returned; sampo lane brief refused T-6089 "waits on T-6044: still building" after T-6044's merge 0ec3dc293 was in foreman/build; four builders lost a turn when the harness refused their .fm-scratch/report.md write ("Subagents should return findings as text"); T-6088's local run spent its output budget thinking 3 times and hit the deadline before step 1; sampo task prove refuses a test-only repair of a trunk red.
> DONE-WHEN: appending to a 1900-char map bullet writes a new bullet; a lane whose merge breaks MapShards is refused at return, not at land :: python3 plugin/tests/run.py test_docs -k MapLineSplit
## Interpretation
Reading 1 (chosen): two changes. (a) The writer: a module bullet appended to a bullet near 2000 characters must start a new bullet. The merge-time writer is train._make_room (train.py 1078) through _append_bullets (1055), _new_shard (1039) and _bullet_blocks (1008); the 2000-character limit is doctor.MAP_LINE_CHARS (doctor.py 617, checked at 633-635), and test_docs.MapShards (tests/test_docs.py 1229) pins it. (b) The refusal at return: sampo lane precheck (lanes.py 1218) runs only lanes._verify (lanes.py 6083) on the lane's own tree; it must also merge current trunk into a scratch tree and run the repo-shape classes that train.shape_classes (train.py 1453) names for the changed files (test_docs for docs/map, test_left_out), so a lane whose merge breaks MapShards is refused at return with that name. Reading 2: enforce the 2000-character rule only in mapmerge.py (merge at 258): ruled out, because mapmerge resolves conflicts at merge time and the lane would still go red at land, where the return check has to see it.
## Assumptions (confidence)
## Acceptance criteria
- [x] appending to a 1900-char map bullet writes a new bullet; a lane whose merge breaks MapShards is refused at return, not at land — verify with `python3 plugin/tests/run.py test_docs -k MapLineSplit`
## Non-goals
## Approach (options → choice → why)
1) Reuse _append_bullets and _bullet_blocks (train.py 1008-1060), MAP_LINE_CHARS (doctor.py 617), shape_classes (train.py 1453) and precheck's _verify path (lanes.py 1218, 6083): a bullet that would pass 1900 characters takes a new bullet key, and the return check runs the shape classes on a trunk merge. fails if: a new bullet key changes the key set that _pure_additions (train.py, just after _bullet_blocks) reads as a plain addition, so a valid merge is refused as an edit. 2) Only the return check, no writer change. fails if: the builder keeps writing 1900-plus bullets, so every return is refused and each costs a turn. 3) Only the writer change, no return check. fails if: the trunk merge still goes red and the lane is refused at land, the failure the task names. Choice 1 (72%). Never let a stubbed Popen's pid reach os.kill/os.killpg; never write real home paths, user names or hosts into tests or commits. 4) Do less: only the map writer's split. fails if: other repo-shape reds still park at the land.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: MapLineSplit red on trunk (a 1900-character bullet that gains an appended module writes a new bullet and still passes test_docs.MapShards; a stub lane whose merge with a stub trunk puts a map line past 2000 characters is refused by lane precheck, named as MapShards, not at land)
2. [x] implementation: the new-bullet rule in train._append_bullets and _make_room (train.py 1055, 1078), and the trunk merge plus train.shape_classes run in lane precheck (lanes.py 1218) through _verify (6083); no docs/map line (no new verb)
## Resume here
<!-- auto -->
- 2026-11-23T03:50:34Z step 1/2: test-first: MapLineSplit red on trunk (a 1900-character bullet that gains an appended module writes a new bullet and still passes test_docs.MapShards; a stub lane whose merge with a stub trunk puts a map line past 2000 characters is refused by lane precheck, named as MapShards, not at land)
- git: worktree-agent-a3448ea7d319ff9d0; 2 uncommitted: plugin/lib/sampo/mapmerge.py, plugin/tests/test_docs.py
- touched since last checkpoint: plugin/tests/test_docs.py, plugin/lib/sampo/mapmerge.py
## Docs impact
none: the code comments and the MapLineSplit docstring say what changed
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_docs -k MapLineSplit` → ✗ exit 1 · Ran 5 tests in 4.2s (1 jobs, 16 at a time; slowest: MapLineSplit 0s; cpu 3.8 s) / FAILED (1 classes: test_docs.MapLineSplit) [ran] [tree f6b1af311c6f] [world c30dcdb9a4] (2026-11-23T03:50:28Z)
- (step 2) `python3 plugin/tests/run.py test_docs -k MapLineSplit` → ✗ exit 1 · Ran 5 tests in 2.2s (1 jobs, 16 at a time; slowest: MapLineSplit 0s; cpu 1.4 s) / FAILED (1 classes: test_docs.MapLineSplit) [ran] [tree 03c8600ffc12] [world c30dcdb9a4] (2026-11-23T03:51:55Z)
- (step 2) `python3 plugin/tests/run.py test_docs -k MapLineSplit` → ✗ exit 1 · Ran 5 tests in 2.0s (1 jobs, 16 at a time; slowest: MapLineSplit 0s; cpu 1.3 s) / FAILED (1 classes: test_docs.MapLineSplit) [ran] [tree 8bc0f205b5fa] [world c30dcdb9a4] (2026-11-23T03:52:28Z)
- (step 2) `python3 plugin/tests/run.py test_docs -k MapLineSplit` → exit 0 · Ran 5 tests in 1.7s (1 jobs, 16 at a time; slowest: MapLineSplit 0s; cpu 1.2 s) / OK [ran] [tree 821661fd9675] [world c30dcdb9a4] (2026-11-23T03:52:36Z)
- (step 2) `python3 plugin/tests/run.py test_left_out` → exit 0 · Ran 4 tests in 5.9s (1 jobs, 16 at a time; slowest: LeftOut 0s; cpu 5.5 s) / OK [ran] [tree 821661fd9675] [world c30dcdb9a4] (2026-11-23T03:52:46Z)
- (step 2) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 141 tests in 19.3s (40 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 7s, DocsProof 3s, DocsImpactResolve 3s; cpu 34.1 s); 2 more green in the cache / OK [ran] [tree 821661fd9675] [world c30dcdb9a4] (2026-11-23T03:53:06Z)
- (step 2) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.2 s) / OK [ran] [tree 821661fd9675] [world c30dcdb9a4] (2026-11-23T03:53:09Z)
- (step 2) `python3 plugin/tests/run.py test_mapmerge` → exit 0 · Ran 20 tests in 6.3s (2 jobs, 16 at a time; slowest: Driver 0s, Resolve 0s; cpu 5.3 s) / OK [ran] [tree 821661fd9675] [world c30dcdb9a4] (2026-11-23T03:53:19Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k LanePrecheck` → exit 0 · Ran 8 tests in 2.0s (8 jobs, 16 at a time; slowest: LanePrecheck.test_a_lane_that_moved_after_its_precheck_runs_again 1s, LanePrecheck.test_a_red_precheck_names_the_criterion_and_keeps_the_passes_before_it 1s, LanePrecheck.test_a_precheck_pass_is_reused_by_the_merge_on_the_same_tree 1s; cpu 5.4 s) / OK [ran] [tree 821661fd9675] [world c30dcdb9a4] (2026-11-23T03:53:22Z)
- (audit intent) `mapmerge splits a merged bullet over 2000 chars into keep-both; precheck runs test_docs/test_left_out on the lane's merge with trunk` → matches both clauses [tree 821661fd9675] (2026-11-23T03:54:53Z)
- (audit adversary) `lane tree archived via git archive and extracted with tarfile data filter into mkdtemp; git env stripped of GIT_*; argv only; tmp removed in finally` → no path escape; a crafted lane tree can't write outside tmp [tree 821661fd9675] (2026-11-23T03:54:53Z)
- (audit operator) `107 MB tree per precheck on tmpfs (28 GB free), 300 s cap, fails open to the land gate` → bounded [tree 821661fd9675] (2026-11-23T03:54:53Z)
- (ac 1) `python3 plugin/tests/run.py test_docs -k MapLineSplit` → exit 0 · Ran 5 tests in 1.5s (1 jobs, 16 at a time; slowest: MapLineSplit 0s; cpu 1.2 s) / OK [ran] [tree 38623f1b7119] [world c30dcdb9a4] (2026-11-23T04:04:54Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip deb23c597)` → as recorded before the merge, after lane tip deb23c597 [tree 38623f1b7119] (2026-11-23T04:04:54Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip deb23c597)` → as recorded before the merge, after lane tip deb23c597 [tree 38623f1b7119] (2026-11-23T04:04:54Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip deb23c597)` → as recorded before the merge, after lane tip deb23c597 [tree 38623f1b7119] (2026-11-23T04:04:54Z)
## Log
- 2026-11-23T03:02:05Z created
- 2026-11-23T03:46:39Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6103.builder.md
- 2026-11-23T03:47:14Z focused
- 2026-11-23T03:47:14Z predicted from its closes: 42 min, 1 attempt(s)
- 2026-11-23T03:53:59Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-23T03:53:59Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T04:01:38Z merged worktree-agent-a3448ea7d319ff9d0 in merge train
- 2026-11-23T04:05:00Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T04:05:04Z done
- 2026-11-23T04:05:04Z land: close commit pending
- 2026-11-23T04:33:09Z committed ac31fc85a (1 file)
- 2026-11-23T04:33:10Z land: close committed
- 2026-11-23T04:33:11Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a3448ea7d319ff9d0
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6102 [FEATURE M, active, 2 steps] The land resolves its own parked conflicts with no lead turn: a lane parked for a code…
- T-6108 [FIX M, done, 2 steps] Sampo task prove accepts a test-only repair of a trunk red: red on the start tree's HEAD… — lesson: a prove's start-tree run must keep the …
- T-6105 [FIX M, planned, 2 steps] A dependency whose merge is already in the integration branch counts as met at brief…
- decision 2026-11-13: T-4491 (two lane checks at once by default) is held out of the trains: on 2026-11-12 two concurrent checks under the 8-core cap each ran past their …
- the similar finished task took 2 steps
- start here (files T-6108 touched): plugin/tests/test_prove.py, plugin/lib/sampo/cli.py
## Close fields
CHANGELOG: Map bullets near the 2000-character limit stay under it when two sides append to them, and a lane whose merge with trunk breaks the map check is refused at precheck (T-6103)
TITLE: Map lines stay under the read limit at merge, and precheck runs the map check on the merge (T-6103)
LESSON: A merge that passes a limit on each side alone can still break it together: check the merged result, and run the repo-shape check on the merge a lane will land as.
NUMBERS: none: a correctness guard; no rate or timing measured
DOCS: none: the code comments and the MapLineSplit docstring say what changed
WHY-NOT-CAUGHT: test_docs.MapShards ran only on a lane's own tree, never on its merge with trunk, and the map merge writer had no line-length check; the new MapLineSplit tests cover both
LENSES: cost: per precheck, one repo archive plus two cheap scans (≤300 s), once per lane precheck; error: any failure returns "", fails open, and the land gate still runs; races: trunk is read before merge-tree, and land merges again; test: test_a_lane_whose_merge_with_trunk_breaks_mapshards_is_refused_at_return fails without the change; input: branch and worktree come from the brief's meta, the trunk sha from rev-parse, git runs with argv only, and the tar uses the data filter
## Measurements
none: a correctness guard; no rate or timing measured
## Why not caught
test_docs.MapShards ran only on a lane's own tree, never on its merge with trunk, and the map merge writer had no line-length check; the new MapLineSplit tests cover both
## Lessons
- A merge that passes a limit on each side alone can still break it together: check the merged result, and run the repo-shape check on the merge a lane will land as.
## Plan gaps
- failed first: step 1 test-first: MapLineSplit red on trunk (a 1900-character bullet that gains an appended module writes…
- failed first: step 2 implementation: the new-bullet rule in train._append_bullets and _make_room (train.py 1055, 1078), …
## Files touched
- plugin/tests/test_docs.py
- plugin/lib/sampo/mapmerge.py
- plugin/lib/sampo/lanes.py
