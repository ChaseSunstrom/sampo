---
id: T-6102
type: FEATURE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-23T03:02:04Z
updated: 2026-11-23T04:01:44Z
asked: verbatim
builder_model: haiku
base: 50464aa9582239cff9d15c477cd224a851ea7d42
base_tree: 300c502feca00be16567876278591d95c01dd766
predict_minutes: 42
predict_attempts: 1
plan0_at: 2026-11-23T03:13:29Z
plan0_scope: []
base_note: Calibration: this plan states Choice 65% where FEATURE M closes (855) held on the first finish 96% of the time: 31 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
pilot_for: 2026-11-23T03:48:50Z
pilot_done_for: 2026-11-23T03:48:50Z
pilot_done_tip: fe230ba6e85ce4d4d2fe7040dea2bea8d9021885
pilot_outcome: exception
builder_returned: 2026-11-23T03:48:50Z
reviewed_tip: fe230ba6e85ce4d4d2fe7040dea2bea8d9021885
ptier: normal
ptier_why: claimed M; 4 files; 337 changed lines; no linked test for plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/train.py
accepted_tip: fe230ba6e85ce4d4d2fe7040dea2bea8d9021885
accepted_at: 1795405791.5
lane_stop: merged 2026-11-23T03:55:13Z
verified: strong
---
# The land resolves its own parked conflicts with no lead turn: a lane parked for a code…
## Raw request
> FEATURE!: The land resolves its own parked conflicts with no lead turn: a lane parked for a code conflict gets a headless Haiku resolve on its worktree (merge trunk, keep both sides, run the lane's own tests and the repo-shape classes), started by the land itself and re-queued when green; two tries, then a hand row naming both sides' hunks. Overlapping lanes that the OVERLAP lines already name are trained one after another with the merge done between, not in one train where the second parks.
> CONTEXT: the user (2026-11-22 21:0x): "try to use haiku for everything instead of sonnet, so we can get more done with the little usage we have left, and for every single failure/possible failure, have automations or something in place so stuff like that doesn't happen again, and cost is saved, and performance, and its faster".
> CONTEXT: failures seen this evening, each needing a lead turn: T-6090 parked on a lanes.py conflict twice, T-5707 and T-6061 parked (lanepilot.py, test_child_launch.py, lanes.py); T-6048 and T-6062 each grew a docs/map line past 2000 chars (test_docs.MapShards red at land); sampo lane recover refused T-6090 "builder's process is alive" after its agent had returned; sampo lane brief refused T-6089 "waits on T-6044: still building" after T-6044's merge 0ec3dc293 was in foreman/build; four builders lost a turn when the harness refused their .fm-scratch/report.md write ("Subagents should return findings as text"); T-6088's local run spent its output budget thinking 3 times and hit the deadline before step 1; sampo task prove refuses a test-only repair of a trunk red.
> DONE-WHEN: a stub conflicting lane is resolved and re-queued by the land with zero lead calls; a failed resolve leaves a hand row after two tries :: python3 plugin/tests/run.py test_lane_train -k SelfResolve
## Interpretation
Reading 1 (chosen): most of the mechanism exists, so the gap is narrower than the title. The land (train.land, train.py 3963) calls _pilot_parks (train.py 3855) for each conflict park (classified by _park_kind, 3842), which calls pilotsig.resolve (pilotsig.py 564) and resolve_run (945): a detached fm-resolver (agents/fm-resolver.md, already model haiku) gets up to RESOLVE_TRIES=2 runs per lane (pilotsig.py 48); a second failure is _stuck (485), which leaves the hand row. Two gaps remain: (a) a green resolve is not put back into the land's own train pass, so the lane waits for a lead to re-queue it; (b) lanes that lane_overlap.overlap (lane_overlap.py 94) names as OVERLAP pairs are batched into one train, so the second one parks. The change: a resolve that returns the lane re-enters the same land's train after the first merge, and the batch is split so each OVERLAP pair trains in successive passes with the merge done between them. Reading 2: run the resolve inline in the land on Claude sonnet or a local model: ruled out, because fm-resolver is already Haiku, pilotsig already holds the claim, the two-try cap and the hand row, and an inline run would hold the train lock for up to VERB_WALL_S.
## Assumptions (confidence)
## Acceptance criteria
- [x] a stub conflicting lane is resolved and re-queued by the land with zero lead calls; a failed resolve leaves a hand row after two tries — verify with `python3 plugin/tests/run.py test_lane_train -k SelfResolve`
## Non-goals
## Approach (options → choice → why)
1) Reuse pilotsig.resolve and resolve_run, _pilot_parks (train.py 3855), lane_overlap.overlap (lane_overlap.py 94) and the land's train composition. A resolve that returns the lane is re-queued into the same land by the normal train pickup, and OVERLAP pairs split the batch. fails if: a re-queued lane conflicts with a lane merged earlier in the same pass, so the re-queue must rerun the repo-shape classes (the train's shape run is the backstop). 2) Run the resolver inline in the land with no detached pilot. fails if: the land holds the train lock for up to two hours and a killed land leaves its marker behind. 3) Only serialize overlapping lanes and leave the re-queue to a lead. fails if: the parked lane still needs a lead turn, which the task names as the failure. Choice 1 (65%). Security: adversary review (this touches the land: the resolver writes to a lane worktree and the re-queue decides what merges). Never let a stubbed Popen's pid reach os.kill/os.killpg; never write real home paths, user names or hosts into tests or commits. 4) Do less: only print the recover launch line in the land's park line. fails if: each conflict still costs a lead turn.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: SelfResolve red on trunk (a stub conflicting park whose stub claude commits a clean resolve is merged by the same land with no lead call; a stub that fails twice leaves a hand row naming both sides' hunks; two lanes that an OVERLAP pair names train in two passes with the merge between them)
2. [x] implementation: the re-queue after a returned resolve (pilotsig.resolve_run 945, train._pilot_parks 3855) and the OVERLAP split of the batch (lane_overlap.overlap 94, the train composition in train.land 3963); no docs/map line (no new verb)
## Resume here
<!-- auto -->
- 2026-11-23T03:41:24Z step 1/2: test-first: SelfResolve red on trunk (a stub conflicting park whose stub claude commits a clean resolve is merged by the same land with no lead call; a stub that fails twice leaves a hand row naming both sides' hunks; two lanes that an OVERLAP pair names train in two passes with the merge between them)
- git: worktree-agent-ad7ea35c5ab4074e0; 1 uncommitted: plugin/tests/test_lane_train.py
- touched since last checkpoint: plugin/lib/sampo/train.py, plugin/tests/test_lanes.py, plugin/tests/test_lane_train.py
## Docs impact
none: the behaviour is documented in the docstrings of resolve_back, _sides and _overlap_split.
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k SelfResolve` → ✗ exit 1 · run.py: no test matches test_lane_train with -k SelfResolve [ran] [tree f2cec25c843b] [world c30dcdb9a4] (2026-11-23T03:24:31Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k SelfResolve` → ✗ exit 1 · Ran 3 tests in 2.1s (1 jobs, 16 at a time; slowest: SelfResolve 1s; cpu 1.7 s) / FAILED (1 classes: test_lane_train.SelfResolve) [ran] [tree b7b6404cb723] [world c30dcdb9a4] (2026-11-23T03:25:14Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k SelfResolve` → ✗ exit 1 · Ran 3 tests in 9.0s (1 jobs, 16 at a time; slowest: SelfResolve 8s; cpu 6.4 s) / FAILED (1 classes: test_lane_train.SelfResolve) [ran] [tree a6ffd2dd1ee0] [world c30dcdb9a4] (2026-11-23T03:26:05Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train -k SelfResolve` → ✗ exit 1 · Ran 3 tests in 8.5s (1 jobs, 16 at a time; slowest: SelfResolve 7s; cpu 6.3 s) / FAILED (1 classes: test_lane_train.SelfResolve) [ran] [tree 0eed9065e104] [world c30dcdb9a4] (2026-11-23T03:26:22Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k SelfResolve` → ✗ exit 1 · Ran 3 tests in 22.2s (1 jobs, 16 at a time; slowest: SelfResolve 10s; cpu 8.7 s) / FAILED (1 classes: test_lane_train.SelfResolve) [ran] [tree bd9fb9c59598] [world c30dcdb9a4] (2026-11-23T03:30:22Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k SelfResolve` → exit 0 · Ran 3 tests in 10.0s (1 jobs, 16 at a time; slowest: SelfResolve 9s; cpu 7.2 s) / OK [ran] [tree 83207b86e275] [world c30dcdb9a4] (2026-11-23T03:30:48Z)
- (step 2) `python3 plugin/tests/run.py test_lane_train -k SelfResolve` → exit 0 · Ran 3 tests in 15.2s (1 jobs, 16 at a time; slowest: SelfResolve 14s; cpu 8.5 s) / OK [ran] [tree 83207b86e275] [world c30dcdb9a4] (2026-11-23T03:31:05Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k SelfResolve` → exit 0 · Ran 5 tests in 5.6s (5 jobs, 16 at a time; slowest: SelfResolve.test_a_lane_accepted_mid_wait_trains_without_waiting_for_a_resolve_that_never_finishes 5s, SelfResolve.test_overlapping_lanes_train_in_two_passes_with_the_merge_between 3s, SelfResolve.test_a_conflict_park_is_resolved_and_merged_by_the_same_land_with_no_lead_call 3s; cpu 7.3 s) / OK [ran] [tree ee33485352c9] [world c30dcdb9a4] (2026-11-23T03:44:19Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k SelfResolve` → exit 0 · Ran 5 tests in 5.8s (5 jobs, 16 at a time; slowest: SelfResolve.test_a_lane_accepted_mid_wait_trains_without_waiting_for_a_resolve_that_never_finishes 5s, SelfResolve.test_overlapping_lanes_train_in_two_passes_with_the_merge_between 3s, SelfResolve.test_a_conflict_park_is_resolved_and_merged_by_the_same_land_with_no_lead_call 3s; cpu 7.7 s) / OK [ran] [tree ee33485352c9] [world c30dcdb9a4] (2026-11-23T03:46:35Z)
- (step 2) `python3 plugin/tests/run.py test_lane_train` → exit 0 · Ran 158 tests in 26.4s (154 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 9s, SelfResolve.test_a_lane_accepted_mid_wait_trains_without_waiting_for_a_resolve_that_never_finishes 6s, SelfResolve.test_a_conflict_park_is_resolved_and_merged_by_the_same_land_with_no_lead_call 5s; cpu 183.9 s; waited 15 s of 26 s wall for a slot (56%), 19 s summed over jobs); 6 more green in the cache / OK [ran] [tree ee33485352c9] [world c30dcdb9a4] (2026-11-23T03:47:02Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k SelfResolve` → exit 0 · Ran 5 tests in 3.9s (5 jobs, 16 at a time; slowest: SelfResolve.test_overlapping_lanes_train_in_two_passes_with_the_merge_between 3s, SelfResolve.test_a_conflict_park_is_resolved_and_merged_by_the_same_land_with_no_lead_call 3s, SelfResolve.test_a_lane_accepted_mid_wait_trains_without_waiting_for_a_resolve_that_never_finishes 2s; cpu 7.5 s) / OK [ran] [tree 87752e57888d] [world c30dcdb9a4] (2026-11-23T03:47:24Z)
- (audit intent) `read the fix diff against the round-1 finding: resolve_back returns when ready or first_ids(peek) has work, keeps resolving, bound RESOLVE_WAIT_S=20 min set at first entry` → matches the finding; loop re-checks resolving next pass [tree 87752e57888d] (2026-11-23T03:49:50Z)
- (audit edge) `deadline reset after the wait ends; a still-running resolve stays parked and is re-queued by the pilot or next land; ConfigDir line uses safe_config_dir` → covered by two new SelfResolve tests; test_suite_hygiene ConfigDir green per builder [tree 87752e57888d] (2026-11-23T03:49:50Z)
- (audit operator) `no new lock or process; one load_briefs + held per 3 s, at most 20 min` → bounded [tree 87752e57888d] (2026-11-23T03:49:50Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k SelfResolve` → exit 0 · Ran 5 tests in 5.2s (5 jobs, 16 at a time; slowest: SelfResolve.test_overlapping_lanes_train_in_two_passes_with_the_merge_between 4s, SelfResolve.test_a_conflict_park_is_resolved_and_merged_by_the_same_land_with_no_lead_call 4s, SelfResolve.test_a_lane_accepted_mid_wait_trains_without_waiting_for_a_resolve_that_never_finishes 2s; cpu 10.2 s) / OK [ran] [tree 2bc0b2a8df9d] [world c30dcdb9a4] (2026-11-23T03:55:28Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fe230ba6e)` → as recorded before the merge, after lane tip fe230ba6e [tree 2bc0b2a8df9d] (2026-11-23T03:55:28Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fe230ba6e)` → as recorded before the merge, after lane tip fe230ba6e [tree 2bc0b2a8df9d] (2026-11-23T03:55:28Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fe230ba6e)` → as recorded before the merge, after lane tip fe230ba6e [tree 2bc0b2a8df9d] (2026-11-23T03:55:28Z)
## Log
- 2026-11-23T03:02:04Z created
- 2026-11-23T03:12:23Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6102.builder.md
- 2026-11-23T03:13:29Z focused
- 2026-11-23T03:13:29Z predicted from its closes: 42 min, 1 attempt(s)
- 2026-11-23T03:35:53Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T03:35:54Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T03:48:50Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T03:48:50Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T03:55:13Z merged worktree-agent-ad7ea35c5ab4074e0 in merge train
- 2026-11-23T03:55:35Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T03:55:39Z done
- 2026-11-23T03:55:39Z land: close commit pending
- 2026-11-23T04:01:42Z committed 479fdefa0 (1 file)
- 2026-11-23T04:01:43Z land: close committed
- 2026-11-23T04:01:44Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ad7ea35c5ab4074e0
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6103 [FIX M, planned, 2 steps] A builder returns a lane that would pass the land's repo-shape gate: its finish check…
- T-6109 [FEATURE M, planned, 2 steps] Every failure becomes an automation without a steer: at each land end and nightly, the…
- T-6108 [FIX M, planned, 2 steps] Sampo task prove accepts a test-only repair of a trunk red: red on the start tree's HEAD…
- decision 2026-11-13: T-4491 (two lane checks at once by default) is held out of the trains: on 2026-11-12 two concurrent checks under the 8-core cap each ran past their …
## Close fields
CHANGELOG: The land re-queues a conflict park its lane pilot resolved so it trains with no lead call, names both sides' hunks in the hand row of a park the pilot gave up on, and trains OVERLAP lanes in successive passes (T-6102).
TITLE: The land resolves its own parked conflicts with no lead turn (T-6102)
LESSON: A parked lane the land can resolve comes back to the same land's queue on its own, and a hand row must name what each side changed.
NUMBERS: none: a behaviour change with no timed metric; SelfResolve (3 tests) and test_lane_train (162 tests) are green.
DOCS: none: the behaviour is documented in the docstrings of resolve_back, _sides and _overlap_split.
LENSES: cost: about 6 git calls per conflict park (once) and about 4 per lane per train pass, each with a 10 s timeout; error: _sides fails open to empty hunks, and a failed resolve leaves the lane parked (fails closed); races: claim written under lock before the detached start; test: test_a_conflict_park_is_resolved_and_merged_by_the_same_land_with_no_lead_call (red at step 1); input: file names from git output go through _name and reach git only after `--`, the tip is hex-validated.
## Measurements
none: a behaviour change with no timed metric; SelfResolve (3 tests) and test_lane_train (162 tests) are green.
## Lessons
- A parked lane the land can resolve comes back to the same land's queue on its own, and a hand row must name what each side changed.
## Plan gaps
- failed first: step 1 test-first: SelfResolve red on trunk (a stub conflicting park whose stub claude commits a clean res…
## Files touched
- plugin/tests/test_lane_train.py
- plugin/lib/sampo/pilotsig.py
- plugin/lib/sampo/train.py
- plugin/tests/test_lanes.py
