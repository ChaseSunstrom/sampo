---
id: T-5791
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T09:16:42Z
updated: 2026-11-22T11:05:56Z
builder_model: sonnet
base: f58a3d4c791079083a8ee6b90c33ccaa6c063364
base_tree: 1cd2c0168645a23829afe840bfa9b8eac836ddce
predict_minutes: 62
predict_attempts: 1
plan0_at: 2026-11-22T09:37:05Z
plan0_scope: []
pilot_for: 2026-11-22T10:39:04Z
review_tree: b4ef90ebf461
changes_asked: a0921ac42dc2f636b
changes_asked_at: 2026-11-22T10:09:24Z
changes_asked_tree: b4ef90ebf461
reviewed_tip: acfa62ae5340b24cf845fea694c53dec39b5d527
accepted_at: 1795344029.2
builder_returned: 2026-11-22T10:39:04Z
lane_stop: merged 2026-11-22T11:04:34Z
verified: strong
unproven: [docs, red]
---
# Live landing's behind verify stops silently: 133 merge records pending since 02:21 with no lane verify running, so tonight's trunk reds (T-5774, T-5782: docs Agents, fmpulse, EnvClassified, StateWriteInventory, LazyPatterns, left_out, claims wording) were found by builders hours later and blocked about 20 closes
## Raw request
> Live landing's behind verify stops silently: 133 merge records pending since 02:21 with no lane verify running, so tonight's trunk reds (T-5774, T-5782: docs Agents, fmpulse, EnvClassified, StateWriteInventory, LazyPatterns, left_out, claims wording) were found by builders hours later and blocked about 20 closes
## Interpretation
Reading 1: live landing's safety net works without a lead watching. A stale pending merge record always gets a verify runner, shape reds are seen within minutes of a merge, and a semantic red between two lanes (each green alone) becomes one express FIX at once, while closes that fail only on that red wait for the fix instead of being left for a hand close. Reading 2: only respawn the runner. Chosen: Reading 1. A respawn alone would revert closed lanes for reds neither caused alone (tonight's reds were all two-lane interactions: a new env name, a new expanduser read, a new agent file against a new docs rule), and the 20 hand closes they caused were the night's biggest stall.
## Assumptions (confidence)
## Acceptance criteria
- [x] A pending merge record older than 20 min with no live verify runner gets one spawned by the land loop or the close sweep — verify with `python3 plugin/tests/run.py test_postmerge -k respawn`
- [x] The behind verify runs the repo-shape classes first and records a shape red within that short pass, before the full suite — verify with `python3 plugin/tests/run.py test_postmerge -k shape_first`
- [x] A red on a merge whose culprit lanes were each green alone files one express trunk-red FIX naming both lanes and the classes, and a close failing only on those classes is queued to close again when it lands — verify with `python3 plugin/tests/run.py test_postmerge -k semantic_red`
## Non-goals
## Approach (options → choice → why)
1) use what exists: pm_spawn on each merge, pm_stuck_line (reports stale pending), pm_after_train (respawns for red). Outcome: the pieces exist. Fails because nothing respawns a pending record whose runner died; 133 records sat pending from 02:21. 2) do less: a cron that runs sampo lane verify every 20 min. Outcome: runs. Fails the harness-parity rule (no cron in headless or sampo code runs) and reverts closed lanes for semantic reds. 3) the land loop and the close sweep call one pm_ensure(p, main): a pending record older than 20 min with no runner holding its claim spawns one. pm_cmd runs c.repo_shape_modules() first as its own short pass and records a shape red at once. When a red's culprit lanes were each green alone at accept (their accept shape runs are on record), it files one express FIX via capture_once keyed on the class set, naming both lanes and the classes, and does not revert. A close whose failing criteria are only classes of an open express FIX is queued to close again when that FIX lands (the land's again() hook). Outcome: reds are found in minutes and fixed by one lane, closes are not wasted. Fails if the culprit attribution is wrong; then the classic revert path still applies to a lane that is red alone. Choice 3 (80%): restores the net and turns its finding into a fix, not a revert storm.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Write red tests: a stale pending record with no runner, shape-first ordering, a two-lane semantic red and the queued close
2. [x] Add pm_ensure and call it from the land loop and the close sweep
3. [x] Shape classes first in pm_cmd; the semantic-red FIX filing via capture_once instead of a revert
4. [x] Queue closes that fail only on an open express FIX's classes to close again when it lands
## Resume here
<!-- auto -->
- 2026-11-22T10:29:04Z step 1/4: Write red tests: a stale pending record with no runner, shape-first ordering, a two-lane semantic red and the queued close
- git: worktree-agent-a59484240985a1fb9; 5 uncommitted: docs/map/files-lib-6.md, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_postmerge.py
- touched since last checkpoint: plugin/lib/sampo/train.py, plugin/tests/test_postmerge.py, plugin/lib/sampo/core.py, docs/map/files-lib-6.md, plugin/lib/sampo/lanes.py
## Docs impact
docs/map/files-lib-6.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_postmerge` → ✗ exit 1 · Ran 24 tests in 19.3s (3 jobs, 16 at a time; slowest: PmSemanticRed 3s, PmShapeFirst 2s, PmRespawn 2s; cpu 7.9 s; waited 5 s of 19 s wall for a slot (27%), 7 s summed over jobs) / FAILED (3 classes: test_postmerge.PmSemanticRed, test_postmerge.PmShapeFirst, test_postmerge.PmRespawn) [ran] [tree af985b40b9dd] [world c30dcdb9a4] (2026-11-22T09:47:09Z)
- (step 2) `python3 plugin/tests/run.py test_postmerge -k respawn` → exit 0 · Ran 8 tests in 24.3s (1 jobs, 16 at a time; slowest: PmRespawn 2s; cpu 1.9 s; waited 20 s of 24 s wall for a slot (83%), 20 s summed over jobs) / OK [ran] [tree 5bd0c0dadeb8] [world c30dcdb9a4] (2026-11-22T09:59:03Z)
- (step 3) `python3 plugin/tests/run.py test_postmerge -k shape_first` → exit 0 · Ran 6 tests in 9.8s (1 jobs, 16 at a time; slowest: PmShapeFirst 2s; cpu 1.9 s; waited 7 s of 10 s wall for a slot (69%), 7 s summed over jobs) / OK [ran] [tree 5bd0c0dadeb8] [world c30dcdb9a4] (2026-11-22T09:59:15Z)
- (step 4) `python3 plugin/tests/run.py test_postmerge -k semantic_red` → exit 0 · Ran 10 tests in 7.8s (1 jobs, 16 at a time; slowest: PmSemanticRed 2s; cpu 2.5 s) / OK [ran] [tree 5bd0c0dadeb8] [world c30dcdb9a4] (2026-11-22T09:59:24Z)
- `python3 plugin/tests/run.py test_postmerge` → ✗ exit 1 · Ran 24 tests in 46.5s (3 jobs, 16 at a time; slowest: PmShapeFirst 4s, PmSemanticRed 4s, PmRespawn 2s; cpu 18.6 s; waited 8 s of 47 s wall for a slot (18%), 13 s summed over jobs) / FAILED (3 classes: test_postmerge.PmShapeFirst, test_postmerge.PmSemanticRed, test_postmerge.PmRespawn) (start tree + this task's tests) [ran] [tree 5bd0c0dadeb8] [world c30dcdb9a4] (2026-11-22T10:00:30Z)
- `python3 plugin/tests/run.py test_postmerge` → exit 0 · Ran 0 tests in 14.7s (0 jobs, 16 at a time; slowest: ; cpu 10.2 s); 24 more green in the cache / OK [ran] [tree 5bd0c0dadeb8] [world c30dcdb9a4] (2026-11-22T10:00:30Z)
- (step 2) `python3 plugin/tests/run.py test_postmerge -k respawn` → exit 0 · Ran 11 tests in 8.1s (1 jobs, 16 at a time; slowest: PmRespawn 2s; cpu 2.1 s) / OK [ran] [tree 3a79b2f0e869] [world c30dcdb9a4] (2026-11-22T10:21:36Z)
- (step 3) `python3 plugin/tests/run.py test_postmerge -k shape_first` → exit 0 · Ran 9 tests in 2.0s (1 jobs, 16 at a time; slowest: PmShapeFirst 1s; cpu 1.7 s) / OK [ran] [tree 3a79b2f0e869] [world c30dcdb9a4] (2026-11-22T10:21:39Z)
- (step 4) `python3 plugin/tests/run.py test_postmerge -k semantic_red` → exit 0 · Ran 14 tests in 1.5s (14 jobs, 16 at a time; slowest: PmSemanticRed.test_semantic_red_a_later_merge_red_on_the_same_classes_files_no_second_fix 1s, PmSemanticRed.test_semantic_red_partners_whose_files_the_red_class_reads_are_named_first 1s, PmSemanticRed.test_semantic_red_is_filed_once 1s; cpu 5.3 s) / OK [ran] [tree 3a79b2f0e869] [world c30dcdb9a4] (2026-11-22T10:21:41Z)
- `python3 plugin/tests/run.py test_postmerge` → ✗ exit 1 · Ran 34 tests in 34.0s (16 jobs, 16 at a time; slowest: PmShapeFirst 2s, PmRespawn 1s, PmSemanticRed.test_semantic_red_partners_whose_files_the_red_class_reads_are_named_first 1s; cpu 19.4 s) / FAILED (11 classes: test_postmerge.PmShapeFirst, test_postmerge.PmRespawn, test_postmerge.PmSemanticRed.test_semantic_red_a_later_merge_red_on_the_same_classes_files_no_second_fix, test_postmerge.PmSemanticRed.test_semantic_red_partners_whose_files_the_red_class_reads_are_named_first, test_postmerge.PmSemanticRed.test_semantic_red_is_filed_once, +6 more) (start tree + this task's tests) [ran] [tree 3a79b2f0e869] [world c30dcdb9a4] (2026-11-22T10:22:54Z)
- `python3 plugin/tests/run.py test_postmerge` → exit 0 · Ran 25 tests in 36.2s (2 jobs, 16 at a time; slowest: PmSemanticRed 13s, PmRespawn 5s; cpu 17.7 s); 9 more green in the cache / OK [ran] [tree 3a79b2f0e869] [world c30dcdb9a4] (2026-11-22T10:22:54Z)
- (ac 1) `python3 plugin/tests/run.py test_postmerge -k respawn` → exit 0 · Ran 11 tests in 2.8s (1 jobs, 16 at a time; slowest: PmRespawn 1s; cpu 2.0 s) / OK [ran] [tree ab08e58c41ee] [world c30dcdb9a4] (2026-11-22T10:30:26Z)
- (ac 2) `python3 plugin/tests/run.py test_postmerge -k shape_first` → exit 0 · Ran 9 tests in 3.7s (1 jobs, 16 at a time; slowest: PmShapeFirst 2s; cpu 2.4 s) / OK [ran] [tree ab08e58c41ee] [world c30dcdb9a4] (2026-11-22T10:30:31Z)
- (ac 3) `python3 plugin/tests/run.py test_postmerge -k semantic_red` → exit 0 · Ran 14 tests in 4.0s (14 jobs, 16 at a time; slowest: PmSemanticRed.test_semantic_red_is_filed_once 1s, PmSemanticRed.test_semantic_red_a_later_merge_red_on_the_same_classes_files_no_second_fix 1s, PmSemanticRed.test_semantic_red_partners_whose_files_the_red_class_reads_are_named_first 1s; cpu 5.6 s) / OK [ran] [tree ab08e58c41ee] [world c30dcdb9a4] (2026-11-22T10:30:36Z)
- `python3 plugin/tests/run.py test_postmerge` → ✗ exit 1 · Ran 34 tests in 36.6s (16 jobs, 16 at a time; slowest: PmShapeFirst 3s, PmRespawn 2s, PmSemanticRed.test_semantic_red_two_lanes_each_green_alone_file_ … _revert 1s; cpu 22.7 s; waited 8 s of 37 s wall for a slot (22%), 60 s summed over jobs) / FAILED (11 classes: test_postmerge.PmRespawn, test_postmerge.PmShapeFirst, test_postmerge.PmSemanticRed.test_semantic_red_is_filed_once, test_postmerge.PmSemanticRed.test_semantic_red_a_later_merge_red_on_the_same_classes_files_no_second_fix, test_postmerge.PmSemanticRed.test_semantic_red_partners_whose_files_the_red_class_reads_are_named_first, +6 more) (start tree + this task's tests) [ran] [tree ab08e58c41ee] [world c30dcdb9a4] (2026-11-22T10:31:37Z)
- `python3 plugin/tests/run.py test_postmerge` → exit 0 · Ran 14 tests in 20.3s (14 jobs, 16 at a time; slowest: PmSemanticRed.test_semantic_red_partners_whose_files_the_red_class_reads_are_named_first 1s, PmSemanticRed.test_semantic_red_a_later_merge_red_on_the_same_classes_files_no_second_fix 1s, PmSemanticRed.test_semantic_red_a_stale_mark_is_no_green_alone_the_lane_tip_moved_since_the_shape_pass 1s; cpu 20.0 s); 20 more green in the cache / OK [ran] [tree ab08e58c41ee] [world c30dcdb9a4] (2026-11-22T10:31:37Z)
- (audit intent) `read the round-1 report; three criteria and full test_postmerge (34) green` → pass: behind verify respawns stale records, runs shape classes first, files one semantic-red FIX [tree ab08e58c41ee] (2026-11-22T10:32:02Z)
- (audit adversary) `checked the shape short-circuit coverage path` → pass: a shape-only result covers no merge; an earlier merge is verified only by its own full run [tree ab08e58c41ee] (2026-11-22T10:32:02Z)
- (audit edge) `checked a missing module, a crashed or timed-out shape pass, and a stale check_shape mark` → pass: no verdict falls through to the full suite; the mark counts only at the lane tip [tree ab08e58c41ee] (2026-11-22T10:32:02Z)
- (audit operator) `checked FOREMAN_NO_BACKGROUND and repeat FIXes` → pass: pm_ensure returns early; a later merge with the same classes reuses the open FIX [tree ab08e58c41ee] (2026-11-22T10:32:03Z)
- (audit maintainer) `read the ensure_pm loop move, TEST_OVERRIDES and the map entry` → pass: low items fixed; shape reds in its tree predate it and T-5796 cleared them on trunk [tree ab08e58c41ee] (2026-11-22T10:32:03Z)
- (ac 1) `python3 plugin/tests/run.py test_postmerge -k respawn` → exit 0 · Ran 11 tests in 3.2s (1 jobs, 16 at a time; slowest: PmRespawn 2s; cpu 2.0 s) / OK [ran] [tree f0a693132d4f] [world c30dcdb9a4] (2026-11-22T10:38:38Z)
- (ac 2) `python3 plugin/tests/run.py test_postmerge -k shape_first` → exit 0 · Ran 9 tests in 3.8s (1 jobs, 16 at a time; slowest: PmShapeFirst 2s; cpu 2.4 s) / OK [ran] [tree f0a693132d4f] [world c30dcdb9a4] (2026-11-22T10:38:43Z)
- (ac 3) `python3 plugin/tests/run.py test_postmerge -k semantic_red` → exit 0 · Ran 14 tests in 13.1s (14 jobs, 16 at a time; slowest: PmSemanticRed.test_semantic_red_a_later_merge_red_on_the_same_classes_files_no_second_fix 1s, PmSemanticRed.test_semantic_red_partners_whose_files_the_red_class_reads_are_named_first 1s, PmSemanticRed.test_semantic_red_is_filed_once 1s; cpu 6.1 s; waited 11 s of 13 s wall for a slot (87%), 93 s summed over jobs) / OK [ran] [tree f0a693132d4f] [world c30dcdb9a4] (2026-11-22T10:38:57Z)
- (audit intent) `read the merge report; three criteria, test_postmerge 34 and test_left_out green after merging trunk` → pass: behind verify respawns, runs shape first, files one semantic-red FIX [tree f0a693132d4f] (2026-11-22T10:40:25Z)
- (audit adversary) `checked the one hand-resolved line` → pass: kept T-5796's identical joinmore call; no logic of the lane changed [tree f0a693132d4f] (2026-11-22T10:40:26Z)
- (audit edge) `ran test_run -k EnvClassified` → pass: FM_POSTMERGE_SHAPE classified, no new env red [tree f0a693132d4f] (2026-11-22T10:40:27Z)
- (audit operator) `checked the conflict that parked it` → pass: merges clean on c2758a942 now [tree f0a693132d4f] (2026-11-22T10:40:27Z)
- (audit maintainer) `read the merge commit` → pass: one conflict, resolved to trunk's side [tree f0a693132d4f] (2026-11-22T10:40:27Z)
- (ac 1) `python3 plugin/tests/run.py test_postmerge -k respawn` → exit 0 · Ran 11 tests in 4.2s (1 jobs, 16 at a time; slowest: PmRespawn 2s; cpu 2.3 s) / OK [ran] [tree c45c18ff95cd] [world c30dcdb9a4] (2026-11-22T11:05:16Z)
- (ac 2) `python3 plugin/tests/run.py test_postmerge -k shape_first` → exit 0 · Ran 9 tests in 6.4s (1 jobs, 16 at a time; slowest: PmShapeFirst 5s; cpu 2.5 s) / OK [ran] [tree c45c18ff95cd] [world c30dcdb9a4] (2026-11-22T11:05:16Z)
- (ac 3) `python3 plugin/tests/run.py test_postmerge -k semantic_red` → exit 0 · Ran 14 tests in 7.5s (14 jobs, 16 at a time; slowest: PmSemanticRed.test_semantic_red_a_later_merge_red_on_the_same_classes_files_no_second_fix 2s, PmSemanticRed.test_semantic_red_is_filed_once 2s, PmSemanticRed.test_semantic_red_a_stale_mark_is_no_green_alone_the_lane_tip_moved_since_the_shape_pass 2s; cpu 6.4 s) / OK [ran] [tree c45c18ff95cd] [world c30dcdb9a4] (2026-11-22T11:05:16Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip acfa62ae5)` → as recorded before the merge, after lane tip acfa62ae5 [tree c45c18ff95cd] (2026-11-22T11:05:16Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip acfa62ae5)` → as recorded before the merge, after lane tip acfa62ae5 [tree c45c18ff95cd] (2026-11-22T11:05:16Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip acfa62ae5)` → as recorded before the merge, after lane tip acfa62ae5 [tree c45c18ff95cd] (2026-11-22T11:05:16Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip acfa62ae5)` → as recorded before the merge, after lane tip acfa62ae5 [tree c45c18ff95cd] (2026-11-22T11:05:16Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip acfa62ae5)` → as recorded before the merge, after lane tip acfa62ae5 [tree c45c18ff95cd] (2026-11-22T11:05:16Z)
## Log
- 2026-11-22T09:16:42Z created
- 2026-11-22T09:36:35Z set priority=urgent
- 2026-11-22T09:36:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5791.builder.md
- 2026-11-22T09:37:05Z focused
- 2026-11-22T09:37:05Z predicted from its closes: 62 min, 1 attempt(s)
- 2026-11-22T10:03:41Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T10:31:52Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T10:39:04Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T11:04:34Z merged worktree-agent-a59484240985a1fb9 in merge train
- 2026-11-22T11:05:28Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T11:05:39Z done
- 2026-11-22T11:05:39Z land: close commit pending
- 2026-11-22T11:05:53Z committed 8898d9ed9 (1 file)
- 2026-11-22T11:05:55Z land: close committed
- 2026-11-22T11:05:56Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a59484240985a1fb9
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- T-5518 [FIX M, done, 3 steps] FIX: one red behind-verify whose automatic revert conflicted stopped every land for… — lesson: A gate that blocks all work must be able to …
- T-4540 [FIX M, done, 2 steps] FIX: a train that passed its gate is thrown away whole when trunk moved meanwhile… — lesson: A lock that guards one writer is not a guard i…
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
## Close fields
CHANGELOG: The behind verify is started again when a pending merge has no runner, runs the repo-shape classes first, and a red between two lanes that were each green alone files one express trunk-red FIX instead of a revert, with blocked closes queued to close again when it lands (T-5791).
TITLE: Behind verify runs unattended: respawn, shape first, semantic-red FIX (T-5791)
LESSON: a safety net that only starts when something remembers to start it fails silently: a loop that already runs must check that its runner is alive.
NUMBERS: none: no metric moves; 133 stuck pending records and about 20 blocked closes were the incident
DOCS: docs/map/files-lib-6.md
WHY-NOT-CAUGHT: none: no test ran a land with a pending record and no runner, nor two green-alone lanes that are red together; test_postmerge covers both now
## Measurements
none: no metric moves; 133 stuck pending records and about 20 blocked closes were the incident
## Why not caught
none: no test ran a land with a pending record and no runner, nor two green-alone lanes that are red together; test_postmerge covers both now
## Lessons
- a safety net that only starts when something remembers to start it fails silently: a loop that already runs must check that its runner is alive.
## Plan gaps
- failed first: step 1 Write red tests: a stale pending record with no runner, shape-first ordering, a two-lane semantic r…
## Files touched
- plugin/tests/test_postmerge.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/train.py
- docs/map/files-lib-6.md
- plugin/lib/sampo/core.py
- CHANGELOG.md
- plugin/agents/fm-fixer.md
- plugin/agents/fm-resolver.md
- plugin/lib/fmdeadfeatures.py
- plugin/lib/fmpilotsig.py
- plugin/lib/fmpulse.py
- plugin/lib/fmtargets.py
- plugin/lib/sampo/deadfeatures.py
- plugin/lib/sampo/pulse.py
- plugin/native/crates/sampo-fast/src/main.rs
- plugin/tests/run.py
- plugin/tests/test_fast_equiv.py
- plugin/tests/test_rename_scan.py
- plugin/tests/test_roles.py
- plugin/tests/test_run.py
