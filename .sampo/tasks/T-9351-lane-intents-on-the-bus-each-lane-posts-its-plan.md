---
id: T-9351
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/bus.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/serve.py, plugin/tests/test_bus.py, plugin/tests/test_lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-12-01T08:44:27Z
updated: 2026-12-03T03:34:02Z
asked: derived
planned_by: run-plan
base: 25d6ead41316083cdc3501c889e0c91154f7fc60
base_tree: a9adcafdcb9269f1c3528fba94a2f5a97c98ce6d
lane_born: 2026-12-03T02:00:18Z
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-12-03T02:00:22Z
plan0_scope: [plugin/lib/sampo/bus.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/serve.py, plugin/tests/test_bus.py, plugin/tests/test_lanepilot.py]
builder_model: haiku
review_tree: 10e3ceb1a21f
changes_asked: a374f50e977093be4
changes_asked_at: 2026-12-03T02:42:03Z
changes_asked_tree: 558088abf23f
ptier: normal
ptier_why: claimed M; 5 files; 392 changed lines; no linked test for plugin/lib/sampo/bus.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, 1 left out
verified: strong
builder_returned: 2026-12-03T02:49:21Z
returned_tip: 1fe6a3c9bc23b0f56f5ae7a3c9952de014c1dfc7
deferred_to: T-10288
deferred_tree: 10e3ceb1a21f
reviewed_tip: 200087f4c6d69e70aa4fbe86a5687d05e597848a
accepted_tip: 200087f4c6d69e70aa4fbe86a5687d05e597848a
accepted_at: 1796267059.1
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-03T03:33:57Z
---
# Lane intents on the bus: each lane posts its planned files and functions at start and its changed functions at each commit; a builder about to edit a function a live peer changed is told to merge that peer's branch first, and the runner's pick reads the posts
## Raw request
> Lane intents on the bus: each lane posts its planned files and functions at start and its changed functions at each commit; a builder about to edit a function a live peer changed is told to merge that peer's branch first, and the runner's pick reads the posts
## Interpretation
Reading 1: each lane posts its planned files and functions at start and its changed functions at each commit; a builder about to edit a function a live peer changed is told to merge that peer's branch first, and the runner's pick reads those posts. Reading 2: lanes post only at land time. Ruled out: a post at land time warns after the conflicting work is already done. Reading 1 holds.
## Assumptions (confidence)
## Acceptance criteria
- [x] a lane posts its planned files and functions at start and its changed functions at each commit — verify with `python3 plugin/tests/run.py test_lanes -k IntentPost`
- [x] a builder about to edit a function a live peer changed is told to merge that peer's branch first — verify with `python3 plugin/tests/run.py test_lanes -k IntentMergeHint`
- [x] the runner pick skips a lane whose planned function a live peer post claims — verify with `python3 plugin/tests/run.py test_lanes -k IntentPick`
## Non-goals
## Approach (options → choice → why)
1. use what exists: post through the existing bus, and read the posts in the runner's pick where it already checks holds; fails if: the bus lacks a per-lane topic, then add one topic keyed by lane id. 2. a separate coordination service that owns the intent records; likely outcome: a new process to run and keep alive, which this batch does not need. 3. do less: post at start only and skip the per-commit posts; likely outcome: a peer's function change made after start goes unseen, so the merge hint misses the conflicts it exists to catch. Choice 1 (75%): the bus and the pick already exist, so the change adds posts and one read path.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/tests/test_serve.py, CHANGELOG.md, plugin/tests/test_lanes.py, plugin/lib/sampo/lanes.py; past FIXes T-6188, T-6239, T-6399, T-6409, T-6412.
## Execution prompt
## Steps
1. [x] Add a red case in plugin/tests/test_lanes.py where a lane start produces no intent post, and make it fail.
2. [x] Post planned files and functions at lane start to the bus, keyed by lane id.
3. [x] Post changed functions at each commit and make the IntentPost case pass.
4. [x] Add a red case where a builder edits a function a live peer changed, and make it expect a merge-first message.
5. [x] Make the builder path emit the merge-first message naming the peer's branch.
6. [x] Read the posts in the runner's pick and skip a lane whose planned function a live post claims, with a red case first.
7. [x] Run each new case by -k per step; the full gate and the review run once at close.
## Resume here
<!-- auto -->
- 2026-12-03T02:40:53Z steps 7/7 done
- git: foreman/T-9351; 5 uncommitted: plugin/lib/sampo/bus.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py, plugin/tests/test_lanes.py
- touched since last checkpoint: plugin/lib/sampo/bus.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py
## Docs impact
none: the posts are internal bus records; no user-facing doc names them
## Verification evidence
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_lanes -k IntentPost 2>&1 | tail -30` → ✗ exit 1 · Ran 1 tests in 12.1s (1 jobs, 14 at a time; slowest: IntentPost 2s; cpu 6.8 s) / FAILED (1 classes: test_lanes.IntentPost) [ran] [tree 52770fb7fbbb] [world c30dcdb9a4] (2026-12-03T02:02:40Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_lanes -k IntentPost 2>&1 | tail -25` → exit 0 · Ran 1 tests in 2.8s (1 jobs, 14 at a time; slowest: IntentPost 1s; cpu 2.0 s) / OK [ran] [tree 957285bbf069] [world c30dcdb9a4] (2026-12-03T02:04:08Z)
- (step 1) `timeout 900 python3 plugin/tests/run.py test_lanes -k IntentPost 2>&1 | tail -25` → exit 0 · Ran 1 tests in 2.8s (1 jobs, 14 at a time; slowest: IntentPost 1s; cpu 2.0 s) / OK [ran] [tree 957285bbf069] [world c30dcdb9a4] (2026-12-03T02:04:08Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k IntentPost` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 14 at a time; slowest: IntentPost 1s; cpu 1.8 s) / OK [ran] [tree 957285bbf069] [world c30dcdb9a4] (2026-12-03T02:04:15Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_lanes -k IntentPost 2>&1 | tail -40` → exit 0 · Ran 3 tests in 3.7s (1 jobs, 14 at a time; slowest: IntentPost 2s; cpu 2.5 s) / OK [ran] [tree ffba09e1a340] [world c30dcdb9a4] (2026-12-03T02:04:31Z)
- (step 3) `timeout 900 python3 plugin/tests/run.py test_lanes -k IntentPost 2>&1 | tail -40` → exit 0 · Ran 3 tests in 3.7s (1 jobs, 14 at a time; slowest: IntentPost 2s; cpu 2.5 s) / OK [ran] [tree ffba09e1a340] [world c30dcdb9a4] (2026-12-03T02:04:31Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_lanes -k IntentMergeHint 2>&1 | head -60` → ✗ exit 1 · Ran 3 tests in 4.7s (1 jobs, 14 at a time; slowest: IntentMergeHint 3s; cpu 3.7 s) / FAILED (1 classes: test_lanes.IntentMergeHint) [ran] [tree 71619bd59931] [world c30dcdb9a4] (2026-12-03T02:05:11Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_lanes -k IntentMergeHint 2>&1 | tail -40` → ✗ exit 1 · Ran 4 tests in 21.8s (1 jobs, 14 at a time; slowest: IntentMergeHint 8s; cpu 4.7 s) / FAILED (1 classes: test_lanes.IntentMergeHint) [ran] [tree 83d069dbfbc1] [world c30dcdb9a4] (2026-12-03T02:07:08Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k IntentPost` → exit 0 · Ran 3 tests in 6.4s (1 jobs, 14 at a time; slowest: IntentPost 4s; cpu 2.4 s) / OK [ran] [tree 558088abf23f] [world c30dcdb9a4] (2026-12-03T02:07:41Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k IntentPost` → exit 0 · Ran 3 tests in 6.3s (1 jobs, 14 at a time; slowest: IntentPost 3s; cpu 2.4 s) / OK [ran] [tree 558088abf23f] [world c30dcdb9a4] (2026-12-03T02:07:49Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k IntentMergeHint` → exit 0 · Ran 4 tests in 11.7s (1 jobs, 14 at a time; slowest: IntentMergeHint 9s; cpu 4.4 s) / OK [ran] [tree 558088abf23f] [world c30dcdb9a4] (2026-12-03T02:08:06Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k IntentMergeHint` → exit 0 · Ran 4 tests in 11.9s (1 jobs, 14 at a time; slowest: IntentMergeHint 9s; cpu 4.4 s) / OK [ran] [tree 558088abf23f] [world c30dcdb9a4] (2026-12-03T02:08:20Z)
- (step 6) `python3 plugin/tests/run.py test_lanes -k IntentPick` → exit 0 · Ran 1 tests in 4.6s (1 jobs, 14 at a time; slowest: IntentPick 2s; cpu 2.1 s) / OK [ran] [tree 558088abf23f] [world c30dcdb9a4] (2026-12-03T02:08:27Z)
- (step 7) `python3 plugin/tests/run.py test_lanes -k Intent` → exit 0 · Ran 8 tests in 6.1s (6 jobs, 14 at a time; slowest: IntentPost 2s, IntentMergeHint.test_an_edit_of_a_function_a_live_peer_changed_is_told_to_merge_its_branch_first 1s, IntentMergeHint.test_the_pre_edit_hook_denies_the_builder_with_the_merge_first_message 1s; cpu 6.8 s) / OK [ran] [tree 558088abf23f] [world c30dcdb9a4] (2026-12-03T02:37:46Z)
- (step 7) `python3 plugin/tests/run.py test_lanes -k Intent` → exit 0 · Ran 11 tests in 9.2s (6 jobs, 14 at a time; slowest: IntentPost 4s, IntentMergeHint.test_the_pre_edit_hook_denies_the_builder_with_the_merge_first_message 2s, IntentMergeHint.test_an_edit_of_a_function_no_peer_changed_is_not_told_anything 2s; cpu 8.2 s; waited 6 s of 9 s wall for a slot (62%), 18 s summed over jobs; left free slots to others: a priority run 2 s of 9 s wall) / OK [ran] [tree a8b6fcdf5221] [world c30dcdb9a4] (2026-12-03T02:43:27Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k IntentPost` → exit 0 · Ran 6 tests in 5.0s (1 jobs, 14 at a time; slowest: IntentPost 3s; cpu 3.4 s) / OK [ran] [tree a8b6fcdf5221] [world c30dcdb9a4] (2026-12-03T02:44:19Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k IntentMergeHint` → exit 0 · Ran 4 tests in 6.6s (4 jobs, 14 at a time; slowest: IntentMergeHint.test_a_write_of_a_file_a_live_peer_changed_is_told_too 2s, IntentMergeHint.test_an_edit_of_a_function_a_live_peer_changed_is_told_to_merge_its_branch_first 2s, IntentMergeHint.test_the_pre_edit_hook_denies_the_builder_with_the_merge_first_message 1s; cpu 5.2 s) / OK [ran] [tree a8b6fcdf5221] [world c30dcdb9a4] (2026-12-03T02:44:19Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k IntentPick` → exit 0 · Ran 1 tests in 3.2s (1 jobs, 14 at a time; slowest: IntentPick 1s; cpu 2.1 s) / OK [ran] [tree a8b6fcdf5221] [world c30dcdb9a4] (2026-12-03T02:44:19Z)
- (audit intent) `fm-reviewer pass (intent, adversary, edge, operator, maintainer); all findings fixed except the 40-min planned-claim lapse (decision) and the guard merge verified by reading fmguard._briefed_lane_merge` → planned claim lapses 40 min after the last start or commit (decision: INTENT_S = 2 x LEASE_S; renewed at start and each commit) [tree a8b6fcdf5221] (2026-12-03T02:44:19Z)
- (audit adversary) `fm-reviewer pass (intent, adversary, edge, operator, maintainer); all findings fixed except the 40-min planned-claim lapse (decision) and the guard merge verified by reading fmguard._briefed_lane_merge` → commit regex widened; hint is a hard deny, its git merge passes fmguard _briefed_lane_merge (read, not run through check_bash) [tree a8b6fcdf5221] (2026-12-03T02:44:19Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge, operator, maintainer); all findings fixed except the 40-min planned-claim lapse (decision) and the guard merge verified by reading fmguard._briefed_lane_merge` → JSON-list and corrupt intents.json no longer crash or get overwritten; non-ASCII paths read unquoted; tests added [tree a8b6fcdf5221] (2026-12-03T02:44:19Z)
- (audit operator) `fm-reviewer pass (intent, adversary, edge, operator, maintainer); all findings fixed except the 40-min planned-claim lapse (decision) and the guard merge verified by reading fmguard._briefed_lane_merge` → peer filter now runs before the git call; no NUMBERS measured: the new checks are one stat per edit when no lane has posted [tree a8b6fcdf5221] (2026-12-03T02:44:19Z)
- (audit maintainer) `fm-reviewer pass (intent, adversary, edge, operator, maintainer); all findings fixed except the 40-min planned-claim lapse (decision) and the guard merge verified by reading fmguard._briefed_lane_merge` → PostToolUse commit test added; drop_intents takes the release's wait; dead branch removed [tree a8b6fcdf5221] (2026-12-03T02:44:19Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k IntentPost` → exit 0 · Ran 6 tests in 4.7s (1 jobs, 14 at a time; slowest: IntentPost 3s; cpu 3.4 s) / OK [ran] [tree f3f6d9e053545d9c5936233ff12df2d17b568dc6] [world c30dcdb9a4] (2026-12-03T02:49:33Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k IntentMergeHint` → exit 0 · Ran 4 tests in 2.5s (4 jobs, 14 at a time; slowest: IntentMergeHint.test_the_pre_edit_hook_denies_the_builder_with_the_merge_first_message 1s, IntentMergeHint.test_an_edit_of_a_function_no_peer_changed_is_not_told_anything 1s, IntentMergeHint.test_a_write_of_a_file_a_live_peer_changed_is_told_too 1s; cpu 4.8 s) / OK [ran] [tree f3f6d9e053545d9c5936233ff12df2d17b568dc6] [world c30dcdb9a4] (2026-12-03T02:49:33Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k IntentPick` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 14 at a time; slowest: IntentPick 1s; cpu 1.5 s) / OK [ran] [tree f3f6d9e053545d9c5936233ff12df2d17b568dc6] [world c30dcdb9a4] (2026-12-03T02:49:33Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree f3f6d9e05354] (2026-12-03T02:57:09Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree f3f6d9e05354] (2026-12-03T02:57:09Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 10e3ceb1a21f] (2026-12-03T03:03:57Z)
- (audit intent) `fm audit run (findings deferred to T-10288)` → ok [tree 10e3ceb1a21f] (2026-12-03T03:03:57Z)
- (audit adversary) `fm audit run (findings deferred to T-10288)` → ok [tree 10e3ceb1a21f] (2026-12-03T03:03:59Z)
- (audit edge) `fm audit run (findings deferred to T-10288)` → ok [tree 10e3ceb1a21f] (2026-12-03T03:03:59Z)
- (audit maintainer) `fm audit run (findings deferred to T-10288)` → ok [tree 10e3ceb1a21f] (2026-12-03T03:04:00Z)
## Log
- 2026-12-01T08:44:27Z created
- 2026-12-02T16:39:06Z planning pass: wrote interpretation, approach, criteria, steps from one model call
- 2026-12-03T02:00:18Z lane: ~/.claude/foreman.lanes/T-9351 on foreman/T-9351
- 2026-12-03T02:00:22Z focused
- 2026-12-03T02:00:22Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-12-03T02:03:59Z set scope=['plugin/lib/sampo/bus.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_bus.py', 'plugin/tests/test_lanepilot.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py']
- 2026-12-03T02:04:02Z scope widened: lanes.py (lane start posts the intent, next to take_scope) and test_lanes.py (the IntentPost, IntentMergeHint, IntentPick cases the criteria run)
- 2026-12-03T02:44:49Z done
- 2026-12-03T02:45:03Z committed 1c17f8f131 (6 files)
- 2026-12-03T02:49:21Z fm run: its session returned; the lane pilot reviews it
- 2026-12-03T03:04:08Z speed note: 3 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/bus.py: out = subprocess.run(["git", "-C", root, "-c", "core.quotePath=false", "show", …; plugin/lib/sampo/bus.py: has = subprocess.run(["git", "-C", root, "rev-parse", "--verify", "-q", f"{bran…; plugin/lib/sampo/bus.py: return subprocess.run(["git", "-C", root, "merge-base", "--is-ancestor", branch… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-03T03:33:57Z merged foreman/T-9351 in merge train
- 2026-12-03T03:34:02Z lane removed: ~/.claude/foreman.lanes/T-9351
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6620 [FIX M, done, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py… — lesson: A state …
- T-8403 [FIX M, blocked, 8 steps] Batch: Repeated failure: another land running; A parked pipeline fix (it changes the p…; Sampo lane recover leaves meta… — lesson: a loc…
- T-5960 [PERFORMANCE M, blocked, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- decision 2026-11-30: [confidence: 80%] [revisit: after 2026-12-14] Keep the runner's exclusive hold on lane files under 256 KB (serve.py, lanepilot.py, test_serve.py); s…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_batch_T6632.py, plugin/tests/test_breaker.py, plugin/tests/test_bus.py, plugin/tests/test_hooks.py, plu…
## Preflight
Changed in scope since this was planned (2026-12-01): plugin/lib/sampo/bus.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/serve.py, plugin/tests/test_bus.py, plugin/tests/test_lanepilot.py; re-ground the plan against them before editing
## Measurements
none: the new hook checks cost one file stat per edit when no lane has posted
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- The lease blocks an edit only while the peer's lease is live: a returned builder's unmerged change is found through its post, not its lease
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/bus.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/serve.py
