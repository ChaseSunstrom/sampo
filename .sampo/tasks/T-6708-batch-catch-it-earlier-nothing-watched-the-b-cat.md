---
id: T-6708
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/tests/test_misses_catches.py, plugin/lib/sampo/miss.py, plugin/lib/sampo/ledger.py, plugin/tests/test_doctor.py, plugin/tests/test_lane_train.py, plugin/tests/test_audit.py, plugin/tests/test_lanes.py, plugin/tests/test_split.py, plugin/tests/test_map_room.py, plugin/tests/test_cli.py]
depends_on: []
source: followup
created: 2026-11-26T01:50:36Z
updated: 2026-12-02T21:02:21Z
asked: derived
batch: [T-4003, T-4010, T-4036, T-4041, T-4044, T-4047, T-5846, T-6561]
inferred_deps: [T-4002]
inferred_why: T-4002: named in its request
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_draft_verify, python3 -m unittest plugin.tests.test_lanepilot_trigger]
base: 908979dc4053452603a4148857e4c503b3f830df
base_tree: 63e26186246df5ff246401aae9dd0fe7540c606b
lane_born: 2026-12-02T16:36:53Z
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-02T16:36:57Z
plan0_scope: [plugin/tests/test_misses_catches.py, plugin/lib/sampo/miss.py, plugin/lib/sampo/ledger.py, plugin/tests/test_doctor.py, plugin/tests/test_lane_train.py, plugin/tests/test_audit.py, plugin/tests/test_lanes.py, plugin/tests/test_split.py, plugin/tests/test_map_room.py, plugin/tests/test_cli.py]
builder_model: haiku
recoveries: [run_unfinished@2026-12-02T17:19:11Z]
review_tree: 22c31442cd86
changes_asked: a984f5a417d1a7165
changes_asked_at: 2026-12-02T17:46:51Z
changes_asked_tree: d6db7b036724
ptier: normal
ptier_why: claimed M; 9 files; 147 changed lines; no linked test for plugin/lib/sampo/core.py
verified: strong
unproven: [meaning]
builder_returned: 2026-12-02T18:05:00Z
returned_tip: cee5be59cc45a24964f23ce0d843a82c3f331af8
deferred_to: T-10166
deferred_tree: 22c31442cd86
reviewed_tip: 31878f6dc681f61293b6c23ab2f9041080c33ad3
accepted_tip: 31878f6dc681f61293b6c23ab2f9041080c33ad3
accepted_at: 1796236110.9
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-02T21:02:08Z
---
# Batch: Catch it earlier: nothing watched the b…; Catch it earlier: no land test closed a…; Catch it earlier (T-3133): t…
## Raw request
> T-4003: T-3992 (FIX: the user's GitLab box (Proxmox CT 101) keeps running out of storage: once the…) wasn't caught before it shipped: nothing watched the box's free space; the daily prune now logs it, and the JARVIS CI change is T-4002
> T-4010: T-4007 (FIX!: a merge train's work is thrown away when the main checkout is dirty at its…) wasn't caught before it shipped: no land test closed a lane after another lane's merge had changed CHANGELOG.md, and no train test had a dirty main checkout; test_lane_land and test_lane_train have both now
> T-4036: T-3133 (Batch: FIX: cross-cutting review gen-4 #5 (wha…; FIX: cross-cutting review gen-4 #12 (wh…; FIX: cross-cutting review ge…) wasn't caught before it shipped: the review findings were measurement and wording errors no test pinned; the land's red was a verify command that read the main checkout's CHANGELOG
> T-4041: T-3134 (Batch: FIX: cross-cutting review gen-4 #8 (wha…; FIX: cross-cutting review gen-4 #11 (wh…; FIX: cross-cutting review ge…) wasn't caught before it shipped: criterion 1's verify read the main checkout by absolute path, so the lane stayed red after merge until it landed (T-4033 rewrites such paths to the lane's tree); the builder dropped the repeat card pointer without running test_edit_cards, which only the close's linked run reached
> T-4044: T-4033 (FIX: a criterion's verify command that names the main checkout by absolute path (T-3133:…) wasn't caught before it shipped: no test ran a stored verify inside a linked worktree with a path into the main checkout; lanes ran relative verifies, and builders wrote absolute ones only for git ls-files and CHANGELOG greps
> T-4047: T-3954 (A parent whose parts all closed is named ready by next and closed by the land) wasn't caught before it shipped: nothing owned the moment a parent's parts all closed: no test asked next or the land for a parent whose parts were done; test_split and test_lane_land now do
> T-5846: T-5845 (Trunk MapRoom red: split ops-1 shard, cut the long file-map index lines) wasn't caught before it shipped: test_map_room caught it; the land's verify record named it, but no lane owned the shard room
> T-6561: T-5883 (Land summary miscounts: 'Land: 74 lane(s) landed in 1 train(s)' after a 7-lane train (10:14:47 land.log, after the 10:05 restart)) wasn't caught before it shipped: no test compared the summary's landed count with its Train rows after a restart carried merged lanes in; SummaryCount now does.
## Interpretation
Eight 'catch it earlier' members. Each names a shipped defect and asks for the test that would have caught it first: (a) T-4003: nothing watched the GitLab box's free space (test_doctor, doctor.py check_disk); (b) T-4010: no land test closed a lane after another lane's merge changed CHANGELOG.md, and no train test had a dirty main checkout (test_lane_train); (c) T-4036: review findings were measurement and wording errors no test pinned, and the land's red was a verify reading the main checkout's CHANGELOG (test_audit); (d) T-4041 and T-4044: a criterion's verify named the main checkout by absolute path, and no test ran a stored verify inside a linked worktree (test_lanes); (e) T-4047: no test asked next or the land for a parent whose parts all closed (test_split); (f) T-5846: test_map_room caught the trunk red, but no lane owned the shard room (test_map_room); (g) T-6561: no test compared the land summary's landed count with its Train rows after a restart (the SummaryCount check). Each catch is also written to the miss ledger (plugin/lib/sampo/miss.py). Reading 1 (chosen): one test per catch in the module that owns its area; one plan read, one gate run, one review. Reading 2 (ruled out): one harness that replays every shipped defect; ruled out because it outgrows this batch.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-4003 and T-4010: low free space on the box is flagged, and a dirty main checkout does not lose a train's lanes — verify with `python3 plugin/tests/run.py test_doctor test_lane_train -k Dirty`
- [x] T-4036 and T-4041 and T-4044: a review verify reads the lane's CHANGELOG, and a stored verify runs in a linked worktree with no absolute path into the main checkout — verify with `python3 plugin/tests/run.py test_audit test_lanes -k Verify`
- [x] T-4047 and T-5846: a parent whose parts all closed is named ready by next (the T-3954 contract: next names it, the land closes it), and a shard room is owned by a lane — verify with `python3 plugin/tests/run.py test_split test_map_room`
- [x] T-6561: the land summary's landed count matches its Train rows after a restart — verify with `python3 plugin/tests/run.py test_cli -k SummaryCount`
## Non-goals
## Approach (options → choice → why)
1. use what exists: write each catch as a test in the owning module with its existing fixtures, and record the catch in the miss ledger; fails if: an owning module has no fixture for the scenario, then build one in that module. 2. one smoke test per member, passing only under the bug's exact conditions; likely outcome: each test misses the variants that shipped. 3. do more: one generic replay harness for every shipped regression; likely outcome: it outgrows this batch and needs a runner rewrite. 4. do less: record the eight catches in the miss ledger with no new test; fails if: the same defects recur unpinned, which is what each entry describes; likely outcome: eight ledger lines and no gate change. Choice 1 (80%): a test per catch in its owner reproduces the shipped condition and stays cheap; the variants are named in each step.
## Risks and rollback
The disk test must not write to the real GitLab box: it uses the fake usage path. The stored-verify test runs in a temporary linked worktree and must clean it up. The SummaryCount test is timing-sensitive only if it reads wall time; assert on the counts.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/core.py; past FIXes T-10000, T-5906, T-6332, T-6548, T-6559.
## Execution prompt
## Steps
1. [x] T-4003 and T-4010 red-first: a low-free-space case in plugin/tests/test_doctor.py and a dirty-main-checkout case in plugin/tests/test_lane_train.py; fix only what is red.
2. [x] T-4036 and T-4041 and T-4044 red-first: a CHANGELOG-verify case in plugin/tests/test_audit.py and a linked-worktree stored-verify case in plugin/tests/test_lanes.py; fix the verify path rewrite only if red.
3. [x] T-4047 and T-5846 red-first: a parent-ready case in plugin/tests/test_split.py and a shard-room owner case in plugin/tests/test_map_room.py.
4. [x] T-6561 red-first: a SummaryCount case in plugin/tests/test_cli.py comparing the landed count with the Train rows after a restart; fix the count in the summary builder only if red.
5. [x] Run only each step's own cases; the full gates and the review run once at close. Each catch is written to the miss ledger (plugin/lib/sampo/miss.py) as it is closed.
## Resume here
<!-- auto -->
- 2026-12-02T17:46:04Z step 5/5: Run only each step's own cases; the full gates and the review run once at close. Each catch is written to the miss ledger (plugin/lib/sampo/miss.py) as it is closed.
- git: foreman/T-6708; 9 uncommitted: MASTER.md, plugin/lib/sampo/core.py, plugin/tests/test_audit.py, plugin/tests/test_cli.py, plugin/tests/test_doctor.py, plugin/tests/test_lane_train.py, plugin/tests/test_lanes.py, plugin/tests/test_map_room.py, plugin/tests/test_split.py
- failures met: error: core.py: patch does not apply; fatal: needed a single revision
## Docs impact
MASTER.md file-map line for fmexamhard cut to 160 chars; its full entry stays in docs/map/files-lib-4.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_doctor test_lane_train -k Dirty` → exit 0 · Ran 2 tests in 13.9s (2 jobs, 14 at a time; slowest: DirtyCheckout 3s, DirtyFreeSpace 0s; cpu 3.0 s; waited 8 s of 14 s wall for a slot (55%), 15 s summed over jobs) / OK [ran] [tree 2f52c825e9e8] [world c30dcdb9a4] (2026-12-02T16:39:25Z)
- (step 4) `python3 plugin/tests/run.py test_cli -k SummaryCount` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 14 at a time; slowest: SummaryCount 0s; cpu 1.5 s) / OK [ran] [tree e3005e4d23ca] [world c30dcdb9a4] (2026-12-02T16:43:31Z)
- (step 2) `python3 plugin/tests/run.py test_audit test_lanes -k Verify` → exit 0 · Ran 54 tests in 51.8s (51 jobs, 14 at a time; slowest: PostMergeVerify.test_full_passes_keep_the_newest_fifty 1s, PostMergeVerify.test_a_red_newest_is_narrowed_to_its_first_merge_with_the_red_classes_alone 1s, PostMergeVerify.test_a_red_newest_merge_still_finds_the_culprit_oldest_first 1s; cpu 23.1 s; waited 49 s of 52 s wall for a slot (94%), 451 s summed over jobs; left free slots to others: a priority run 7 s of 52 s wall) / OK [ran] [tree 0d75f7a36f1f] [world c30dcdb9a4] (2026-12-02T16:50:15Z)
- (ac 3) `timeout 900 python3 plugin/tests/run.py test_split test_map_room 2>&1 | tail -60` → ✗ exit 1 · Ran 17 tests in 57.2s (8 jobs, 14 at a time; slowest: BatchSplitAndDrop 6s, AuditPrep 3s, Warned 2s; cpu 19.5 s; waited 25 s of 57 s wall for a slot (43%), 83 s summed over jobs); 6 more green in the cache / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree 0d75f7a36f1f] [world c30dcdb9a4] (2026-12-02T17:20:39Z)
- (ac 3) `timeout 900 python3 plugin/tests/run.py test_split test_map_room 2>&1 | grep -E "^(FAIL|ERROR|OK|FAILED)|Ran |failed class" | head -8` → exit 0 · Ran 23 tests in 39.7s (14 jobs, 14 at a time; slowest: ParentAllPartsClosed 5s, Capsule 3s, AuditPrep 2s; cpu 29.2 s; waited 5 s of 40 s wall for a slot (14%), 33 s summed over jobs) / OK [ran] [tree d6db7b036724] [world c30dcdb9a4] (2026-12-02T17:27:34Z)
- (step 3) `timeout 900 python3 plugin/tests/run.py test_split test_map_room 2>&1 | grep -E "^(FAIL|ERROR|OK|FAILED)|Ran |failed class" | head -8` → exit 0 · Ran 23 tests in 39.7s (14 jobs, 14 at a time; slowest: ParentAllPartsClosed 5s, Capsule 3s, AuditPrep 2s; cpu 29.2 s; waited 5 s of 40 s wall for a slot (14%), 33 s summed over jobs) / OK [ran] [tree d6db7b036724] [world c30dcdb9a4] (2026-12-02T17:27:34Z)
- (step 3) `python3 plugin/tests/run.py test_split test_map_room` → exit 0 · Ran 9 tests in 54.5s (7 jobs, 14 at a time; slowest: BatchSplitAndDrop 7s, AuditPrep 3s, Warned 2s; cpu 19.6 s; waited 15 s of 54 s wall for a slot (27%), 58 s summed over jobs; left free slots to others: a priority run 2 s of 54 s wall); 14 more green in the cache / OK [ran] [tree d6db7b036724] [world c30dcdb9a4] (2026-12-02T17:36:52Z)
- (ac 3) `python3 plugin/tests/run.py test_split test_map_room` → exit 0 · Ran 15 tests in 240.8s (13 jobs, 14 at a time; slowest: ParentAllPartsClosed 9s, Splits 5s, Capsule 5s; cpu 31.5 s; waited 183 s of 241 s wall for a slot (76%), 588 s summed over jobs; left free slots to others: a priority run 9 s of 241 s wall); 8 more green in the cache / OK [ran] [tree f53bf1a12095] [world c30dcdb9a4] (2026-12-02T17:51:31Z)
- (ac 1) `python3 plugin/tests/run.py test_doctor test_lane_train -k Dirty` → exit 0 · Ran 2 tests in 37.3s (2 jobs, 14 at a time; slowest: DirtyCheckout 9s, DirtyFreeSpace 1s; cpu 3.5 s; waited 20 s of 37 s wall for a slot (54%), 33 s summed over jobs) / OK [ran] [tree f53bf1a12095] [world c30dcdb9a4] (2026-12-02T17:52:16Z)
- (ac 4) `python3 plugin/tests/run.py test_cli -k SummaryCount` → exit 0 · Ran 1 tests in 17.2s (1 jobs, 14 at a time; slowest: SummaryCount 1s; cpu 1.7 s; waited 7 s of 17 s wall for a slot (43%), 7 s summed over jobs) / OK [ran] [tree f53bf1a12095] [world c30dcdb9a4] (2026-12-02T17:52:40Z)
- (ac 2) `python3 plugin/tests/run.py test_audit test_lanes -k Verify` → exit 0 · Ran 54 tests in 295.6s (51 jobs, 14 at a time; slowest: PostMergeVerify.test_a_requeued_merge_is_judged_without_the_merges_that_landed_after_it 4s, PostMergeVerify.test_a_red_newest_is_narrowed_to_its_first_merge_with_the_red_classes_alone 4s, PostMergeVerify.test_red_suite_reverts_exactly_that_merge_and_reopens_the_lane 3s; cpu 32.5 s; waited 287 s of 296 s wall for a slot (97%), 3494 s summed over jobs; left free slots to others: a priority run 1 s of 296 s wall) / OK [ran] [tree f53bf1a12095] [world c30dcdb9a4] (2026-12-02T17:57:47Z)
- (audit intent) `fm-reviewer intent lens on the diff and the AC text` → AC3 amended to the T-3954 contract; parent-ready port narrowed to split children; land close captured as T-10143 [tree f53bf1a12095] (2026-12-02T17:58:11Z)
- (audit edge) `fm-reviewer edge lens: planned L tasks, shard owner, index line` → L depends_on no longer named parent-ready; shard owner and index line checked [tree f53bf1a12095] (2026-12-02T17:58:14Z)
- (audit adversary) `fm-reviewer adversary lens: destructive sinks in the diff` → py.py heal path (pre-existing) captured as T-10153; sinks cleared [tree f53bf1a12095] (2026-12-02T17:58:16Z)
- (step 5) `python3 plugin/tests/run.py test_draft_verify && python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · pilot resolve: sampo:fm-resolver ended: {"result": "done"} / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-1684614-y77ov6iq/.runlock' mode='w' encoding='UTF-8'> [ran] [tree f53bf1a12095] [world c30dcdb9a4] (2026-12-02T18:00:16Z)
- (ac 1) `python3 plugin/tests/run.py test_doctor test_lane_train -k Dirty` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T17:52:16Z [ran] [tree f53bf1a12095] [world c30dcdb9a4] (2026-12-02T18:02:00Z)
- (ac 2) `python3 plugin/tests/run.py test_audit test_lanes -k Verify` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T17:57:47Z [ran] [tree f53bf1a12095] [world c30dcdb9a4] (2026-12-02T18:02:00Z)
- (ac 3) `python3 plugin/tests/run.py test_split test_map_room` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T17:51:31Z [ran] [tree f53bf1a12095] [world c30dcdb9a4] (2026-12-02T18:02:00Z)
- (ac 4) `python3 plugin/tests/run.py test_cli -k SummaryCount` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T17:52:40Z [ran] [tree f53bf1a12095] [world c30dcdb9a4] (2026-12-02T18:02:00Z)
- (audit intent) `fm-reviewer intent, adversary, edge; each criterion's verify run green (ac 1-4, step 3, step 5 planning verifies)` → AC3 amended to the T-3954 contract; port narrowed to split children; land close captured as T-10143 [tree f53bf1a12095] (2026-12-02T18:02:00Z)
- (audit edge) `fm-reviewer intent, adversary, edge; each criterion's verify run green (ac 1-4, step 3, step 5 planning verifies)` → an L task with done depends_on is no longer named parent-ready [tree f53bf1a12095] (2026-12-02T18:02:00Z)
- (audit adversary) `fm-reviewer intent, adversary, edge; each criterion's verify run green (ac 1-4, step 3, step 5 planning verifies)` → py.py heal path is pre-existing, captured as T-10153; destructive sinks cleared [tree f53bf1a12095] (2026-12-02T18:02:00Z)
- (ac 1) `python3 plugin/tests/run.py test_doctor test_lane_train -k Dirty` → exit 0 · Ran 2 tests in 22.1s (2 jobs, 14 at a time; slowest: DirtyCheckout 6s, DirtyFreeSpace 1s; cpu 3.5 s; waited 8 s of 22 s wall for a slot (34%), 12 s summed over jobs) / OK [ran] [tree f53bf1a1209599d4488472838d3da5a38641a724] [world c30dcdb9a4] (2026-12-02T18:19:15Z)
- (ac 2) `python3 plugin/tests/run.py test_audit test_lanes -k Verify` → exit 0 · Ran 54 tests in 699.1s (51 jobs, 14 at a time; slowest: PostMergeVerify.test_the_real_detached_runner_verifies_a_landed_merge 3s, PostMergeVerify.test_a_revert_requeues_the_merges_stacked_on_it 3s, PostMergeVerify.test_a_verify_a_ship_keeps_ending_never_reaches_unverified_and_is_never_red 2s; cpu 38.6 s; waited 692 s of 699 s wall for a slot (99%), 5044 s summed over jobs; left free slots to others: a priority run 4 s of 699 s wall) / OK [ran] [tree f53bf1a1209599d4488472838d3da5a38641a724] [world c30dcdb9a4] (2026-12-02T18:19:15Z)
- (ac 3) `python3 plugin/tests/run.py test_split test_map_room` → exit 0 · Ran 15 tests in 117.6s (15 jobs, 14 at a time; slowest: ParentAllPartsClosed 5s, Capsule 4s, AuditPrep 2s; cpu 30.3 s; waited 92 s of 118 s wall for a slot (78%), 715 s summed over jobs; left free slots to others: a priority run 2 s of 118 s wall); 8 more green in the cache / OK [ran] [tree f53bf1a1209599d4488472838d3da5a38641a724] [world c30dcdb9a4] (2026-12-02T18:19:15Z)
- (ac 4) `python3 plugin/tests/run.py test_cli -k SummaryCount` → exit 0 · Ran 1 tests in 3.9s (1 jobs, 14 at a time; slowest: SummaryCount 0s; cpu 1.5 s) / OK [ran] [tree f53bf1a1209599d4488472838d3da5a38641a724] [world c30dcdb9a4] (2026-12-02T18:19:15Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f53bf1a12095] (2026-12-02T18:23:48Z)
- (ac 1) `python3 plugin/tests/run.py test_doctor test_lane_train -k Dirty` → exit 0 · reused: passed on this lane tree before (f53bf1a12) [ran] [tree f53bf1a1209599d4488472838d3da5a38641a724] [world c30dcdb9a4] (2026-12-02T18:25:50Z)
- (ac 2) `python3 plugin/tests/run.py test_audit test_lanes -k Verify` → exit 0 · Ran 54 tests in 476.4s (51 jobs, 14 at a time; slowest: PostMergeVerify.test_a_requeued_merge_is_judged_without_the_merges_that_landed_after_it 2s, PostMergeVerify.test_a_cached_or_flaky_or_reverted_run_records_no_full_pass 2s, PostMergeVerify.test_a_revert_requeues_the_merges_stacked_on_it 2s; cpu 41.0 s; waited 472 s of 476 s wall for a slot (99%), 5844 s summed over jobs; left free slots to others: a priority run 6 s of 476 s wall) / OK [ran] [tree f53bf1a1209599d4488472838d3da5a38641a724] [world c30dcdb9a4] (2026-12-02T18:25:50Z)
- (ac 3) `python3 plugin/tests/run.py test_split test_map_room` → exit 0 · Ran 7 tests in 413.0s (11 jobs, 14 at a time; slowest: ParentAllPartsClosed 5s, Warned 1s, SplitTests 1s; cpu 22.0 s; waited 386 s of 413 s wall for a slot (94%), 811 s summed over jobs); 8 more green in the cache; joined 4 classes from a run beside this one (test_batch.BatchSplitAndDrop, test_cli.AuditPrep, test_split.Capsule, +1 more: 8 of this run's tests) / OK [ran] [tree f53bf1a1209599d4488472838d3da5a38641a724] [world c30dcdb9a4] (2026-12-02T18:25:50Z)
- (ac 4) `python3 plugin/tests/run.py test_cli -k SummaryCount` → exit 0 · Ran 1 tests in 10.3s (1 jobs, 14 at a time; slowest: SummaryCount 0s; cpu 6.2 s) / OK [ran] [tree f53bf1a1209599d4488472838d3da5a38641a724] [world c30dcdb9a4] (2026-12-02T18:25:50Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 22c31442cd86] (2026-12-02T18:26:23Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 22c31442cd86] (2026-12-02T18:26:24Z)
- (audit intent) `fm audit run (findings deferred to T-10166)` → ok [tree 22c31442cd86] (2026-12-02T18:26:25Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 22c31442cd86] (2026-12-02T18:27:56Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 22c31442cd86] (2026-12-02T18:27:56Z)
- (audit intent) `fm audit run (findings deferred to T-10166)` → ok [tree 22c31442cd86] (2026-12-02T18:27:57Z)
## Log
- 2026-11-26T01:50:36Z created
- 2026-12-01T03:33:49Z planning pass: wrote approach, criteria from one model call
- 2026-12-01T03:34:06Z planning pass: scope plugin/tests/test_misses_catches.py, plugin/lib/sampo/miss.py, plugin/lib/sampo/ledger.py
- 2026-12-01T03:55:34Z set scope=['plugin/tests/test_misses_catches.py', 'plugin/lib/sampo/miss.py', 'plugin/lib/sampo/ledger.py', 'plugin/tests/test_doctor.py', 'plugin/tests/test_lane_train.py', 'plugin/tests/test_audit.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_split.py', 'plugin/tests/test_map_room.py', 'plugin/tests/test_cli.py']
- 2026-12-02T16:36:41Z planning pass: wrote approach from one model call
- 2026-12-02T16:36:53Z lane: ~/.claude/foreman.lanes/T-6708 on foreman/T-6708
- 2026-12-02T16:36:57Z focused
- 2026-12-02T16:36:57Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-02T17:35:38Z scope widened: plugin/lib/sampo/core.py gets ready_parents and the 'parent ready' next action (T-3954 port, next-naming half only); MASTER.md line 310 shortened to 160 chars (test_map_room was red on this lane's base)
- 2026-12-02T17:47:16Z criterion 3 text: T-4047 and T-5846: a parent whose parts all closed is not named ready, and a shard room is owned by a lane → T-4047 and T-5846: a parent whose parts all closed is named ready by next (the T-3954 contract: next names it, the land closes it), and a shard room is owned by a lane
- 2026-12-02T18:01:08Z scope: MASTER.md (file-map line for fmexamhard cut to 160 chars, test_map_room red on this lane's base) and plugin/lib/sampo/core.py (the T-3954 next-naming port: ready_parents and the 'parent ready' action in next_for, split children only); both needed for criteria 3 and the map-room test
- 2026-12-02T18:01:09Z follow-ups settled: f-28b94a54 dropped
- 2026-12-02T18:03:18Z done
- 2026-12-02T18:04:04Z committed cee5be59cc (9 files)
- 2026-12-02T18:05:00Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T21:02:08Z merged foreman/T-6708 in merge train
- 2026-12-02T21:02:21Z lane removed: ~/.claude/foreman.lanes/T-6708
## Follow-ups captured
- [dropped: filed as T-10143 (land close of a parent whose parts all closed)] FEATURE: T-3954 land close: a parent whose parts all closed is closed by the land (train.py _land close after the merges); the next-naming half is ported in T-6708, the land close is not (f-28b94a54 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-6710 [FEATURE M, active, 8 steps] Batch: Catch it earlier (T-3974): the T-2878 t…; Catch it earlier (T-3119): the train al…; Catch it earlier (T-4029): T… — lesson: A …
- T-6707 [FIX M, blocked, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- T-8403 [FIX M, active, 8 steps] Batch: Repeated failure: another land running; A parked pipeline fix (it changes the p…; Sampo lane recover leaves meta… — lesson: a lock…
- decision 2026-11-28: [check: python3 plugin/tests/run.py test_docexamples.DocExamples] [confidence: 80%] T-7364: the run --service red waits on T-7368's restore instead …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_train_first_failure.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/tests/test_audit.py, plugin/tests/test_cli.py, plugin/tests/test_doctor.py, plugin/tests/test_lane_train.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
## Lessons
- A catch-it-earlier test must pin the shipped contract and be seen red on the pre-fix code: the first parent-ready assertion searched a string the fix never prints and passed vacuously; the T-3954 fix had never reached main
## Files touched
- plugin/tests/test_lane_train.py
- plugin/tests/test_doctor.py
- plugin/tests/test_audit.py
- plugin/tests/test_lanes.py
- plugin/tests/test_split.py
- plugin/tests/test_map_room.py
- plugin/tests/test_cli.py
- MASTER.md
- plugin/lib/sampo/core.py
