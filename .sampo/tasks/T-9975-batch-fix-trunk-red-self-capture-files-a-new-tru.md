---
id: T-9975
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/tests/test_guard_option_inventory.py, plugin/lib/fmguard.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/eco.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/tests/test_trunk_red_capture.py]
depends_on: []
source: user
created: 2026-12-02T08:49:52Z
updated: 2026-12-03T07:06:27Z
asked: derived
rival_at: 2026-12-02T08:53:59Z
rival_split: true
lane_branch: foreman/T-9975
base: 484e4284ee4e9432b8038fae2a5d806af3378981
base_tree: 9c9d40b95df46181e8b1b0441d8fedc6d1b41b56
lane_born: 2026-12-02T21:05:21Z
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-12-02T21:05:34Z
plan0_scope: [plugin/tests/test_guard_option_inventory.py, plugin/lib/fmguard.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/selfcheck.py]
builder_model: haiku
paused_tree: aba02e6cbe1cc1034d8bff2ae578fbaa75b6aca0
run_kept: ~/.claude/foreman.lanes/T-9975
inferred_deps: [T-7711, T-7772, T-7856, T-7860, T-7896]
inferred_why: T-7711: named in its request; T-7772: named in its request; T-7856: named in its request; T-7860: named in its request; T-7896: named in its request
---
# Batch: FIX: trunk-red self-capture files a new…; Trunk red: test_guard_option_inventory.…; Trunk red: test_guard_option… (part 1/2)
## Raw request
> > T-7772: FIX: trunk-red self-capture files a new task per land for the same red set (17+ 'Trunk red: test_guard_option_inventory.OptionInventory, …' captures, T-7711..T-7763); dedupe by the sorted red class set, append the new sha to the open task, and fold the existing duplicates into one
> > T-7856: Trunk red: test_guard_option_inventory.OptionInventory, test_close_fields_trailer.ContractAsksForTrailers, test_land_empty_lane.EmptyLane, test_lane_train.Covered, test_lane_train.Train
> > 
> > The repo-shape classes fail on trunk at 5ff80ee08; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> > T-7860: Trunk red: test_guard_option_inventory.OptionInventory, test_private_sink_inventory.PrivateSinkInventory, test_private_terms.Unreadable, test_selfcheck.SelfCheck
> > 
> > The repo-shape classes fail on trunk at eacc49327; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> > T-7896: Trunk red: test_private_sink_inventory.PrivateSinkInventory, test_private_terms.Unreadable
> > 
> > The repo-shape classes fail on trunk at 6c9e1ecb9; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> > T-7898: Trunk red: test_private_sink_inventory.PrivateSinkInventory, test_private_terms.Unreadable, test_baseline_close.CloseThroughFinish
> > 
> > The repo-shape classes fail on trunk at 6c9e1ecb9; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> > T-7904: Trunk red: test_private_sink_inventory.PrivateSinkInventory, test_private_terms.Unreadable, test_guard.DataPythonAfter
> > 
> > The repo-shape classes fail on trunk at 6c9e1ecb9; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> > T-7925: Trunk red: test_private_sink_inventory.PrivateSinkInventory, test_private_terms.Unreadable, test_selfcheck.SelfCheck
> > 
> > The repo-shape classes fail on trunk at a1054a89a; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> > T-7988: Trunk red: test_private_sink_inventory.PrivateSinkInventory, test_suite_hygiene.SuiteHygiene, test_private_terms.Unreadable
> > 
> > The repo-shape classes fail on trunk at bf16ea53c; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
## Interpretation
Reading 1: do T-7772, T-7856, T-7860, T-7896, T-7898, T-7904, T-7925, T-7988 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8443. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7772: trunk-red captures dedupe by the sorted red class set, with a migration that folds the existing duplicates — verify with `python3 plugin/tests/run.py test_trunk_red_capture -k Dedupe`
- [ ] T-7856: OptionInventory, ContractAsksForTrailers, EmptyLane, Covered and Train pass on trunk — verify with `python3 plugin/tests/run.py test_guard_option_inventory -k OptionInventory && python3 plugin/tests/run.py test_close_fields_trailer -k ContractAsksForTrailers && python3 plugin/tests/run.py test_land_empty_lane -k EmptyLane && python3 plugin/tests/run.py test_lane_train -k Covered && python3 plugin/tests/run.py test_lane_train -k Train`
- [ ] T-7860: OptionInventory, PrivateSinkInventory, Unreadable and SelfCheck pass on trunk — verify with `python3 plugin/tests/run.py test_guard_option_inventory -k OptionInventory && python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory && python3 plugin/tests/run.py test_private_terms -k Unreadable && python3 plugin/tests/run.py test_selfcheck -k SelfCheck`
- [ ] T-7896: PrivateSinkInventory and Unreadable pass on trunk — verify with `python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory && python3 plugin/tests/run.py test_private_terms -k Unreadable`
- [ ] T-7898: PrivateSinkInventory, Unreadable and CloseThroughFinish pass on trunk — verify with `python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory && python3 plugin/tests/run.py test_private_terms -k Unreadable && python3 plugin/tests/run.py test_baseline_close -k CloseThroughFinish`
- [ ] T-7904: PrivateSinkInventory, Unreadable and DataPythonAfter pass on trunk — verify with `python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory && python3 plugin/tests/run.py test_private_terms -k Unreadable && python3 plugin/tests/run.py test_guard -k DataPythonAfter`
- [ ] The repo-shape classes named in the raw request pass on trunk: OptionInventory, PrivateSinkInventory, Unreadable, SelfCheck and SuiteHygiene — verify with `python3 plugin/tests/run.py test_guard_option_inventory -k OptionInventory && python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory && python3 plugin/tests/run.py test_private_terms -k Unreadable && python3 plugin/tests/run.py test_selfcheck -k SelfCheck && python3 plugin/tests/run.py test_suite_hygiene -k SuiteHygiene`
- [ ] T-7925: PrivateSinkInventory, Unreadable and SelfCheck pass on trunk — verify with `python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory && python3 plugin/tests/run.py test_private_terms -k Unreadable && python3 plugin/tests/run.py test_selfcheck -k SelfCheck`
- [ ] T-7988: PrivateSinkInventory, SuiteHygiene and Unreadable pass on trunk — verify with `python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory && python3 plugin/tests/run.py test_suite_hygiene -k SuiteHygiene && python3 plugin/tests/run.py test_private_terms -k Unreadable`
- [ ] Fix them or find what turned them red: the five repo-shape classes pass on trunk, OptionInventory, PrivateSinkInventory, Unreadable, SelfCheck and SuiteHygiene — verify with `python3 plugin/tests/run.py test_guard_option_inventory -k OptionInventory && python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory && python3 plugin/tests/run.py test_private_terms -k Unreadable && python3 plugin/tests/run.py test_selfcheck -k SelfCheck && python3 plugin/tests/run.py test_suite_hygiene -k SuiteHygiene`
## Non-goals
## Approach (options → choice → why)
1. use what exists: write the failing tests for all eight members first, then fix the shared red classes (OptionInventory, PrivateSinkInventory, Unreadable, SuiteHygiene) once, and fix the self-capture dedupe (T-7772) in its own change. The dedupe key is the sorted set of trunk's red classes, parsed from the red output (not from the truncated task title) with the landing lane's own newly-red classes stripped first; it is stored as a trunk_red_key frontmatter field. An open task with that key gets the new sha appended; a task is filed only when none exists. A one-shot, idempotent migration folds the existing T-7711..T-7763 duplicates in its own change: lowest id kept, shas appended, the rest closed with a duplicate-of reference. Before fixing a repo-shape class, find the commit that turned it red by running it in a git worktree at each sha between 5ff80ee08 and bf16ea53c (never in the working tree); then fix the source if the change was unintended, or update the inventory only if the source change was intended. Likely outcome: the shared classes close most members together. 2. do less: do only T-7772 and the OptionInventory class, and leave the other classes red; fails if: PrivateSinkInventory and Unreadable keep the other members refused. 3. one plan read and one commit for the batch, each step running its own -k tests; fails if: the dedupe change alters the capture set the other members rely on, or an exact-set key misses duplicates whose sets drift (overlap matching is the fallback, rejected because it merges distinct reds). The module name test_trunk_red_capture is assumed for T-7772; the criterion fails until a module with that name and a Dedupe test exists. Choice 1 (55%): the shared classes repeat across members, the dedupe change is independent enough to keep separate, and the per-sha worktree bisect is the cheapest way to tell a source regression from a stale inventory. Not checked by running tests (planning runs none).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_guard.py, plugin/tests/test_guard_sampo.py, CHANGELOG.md, plugin/lib/sampo/hooks.py, plugin/tests/test_selfgate.py; past FIXes T-3538, T-6668, T-6689, T-6745, T-7148.
## Execution prompt
## Steps
1. [x] T-7772: write the failing Dedupe test first; key trunk-red captures on the sorted trunk red class set (lane's own new reds stripped, parsed from the red output, trunk_red_key frontmatter); append the sha to the open task with that key, file only when none exists
2. [x] T-7772 migration: one-shot idempotent fold of the open Trunk red duplicates T-7711..T-7763 into the lowest id, closing the rest duplicate-of; own change, no file deletion
3. [ ] Bisect: for each repo-shape class (OptionInventory, PrivateSinkInventory, Unreadable, SelfCheck, SuiteHygiene) run it in a git worktree at each sha from 5ff80ee08 to bf16ea53c; record the commit that turned it red in the task log before any fix  <- CURRENT
4. [ ] T-7856: fix OptionInventory, ContractAsksForTrailers, EmptyLane, Covered, Train per the bisect result: source if the change was unintended, inventory only if intended
5. [ ] T-7860: fix OptionInventory, PrivateSinkInventory, Unreadable, SelfCheck per the bisect result
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_trunk_red_capture -k Dedupe` → ✗ exit 1 · run.py: no test matches test_trunk_red_capture with -k Dedupe [ran] [world c30dcdb9a4] (2026-12-02T09:09:00Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_option_inventory -k OptionInventory && python3 plugin/tests/run.py test_close_fields_trailer -k ContractAsksForTrailers && python3 plugin/tests/run.py test_land_empty_lane -k EmptyLane && python3 plugin/tests/run.py test_lane_train -k Covered && python3 plugin/tests/run.py test_lane_train -k Train` → ✗ exit 1 · Ran 9 tests in 61.1s (9 jobs, 13 at a time; slowest: EmptyLane.test_a_never_built_lane_is_named_empty_and_its_task_stays_open_beside_a_landed_lane 8s, EmptyLane.test_drop_empty_removes_a_clean_empty_lane_and_returns_its_task_to_the_queue 7s, EmptyLane.test_a_lane_landed_under_another_tasks_merge_is_not_empty_and_never_dropped 6s; cpu 12.1 s; waited 40 s of 61 s wall for a slot (66%), 174 s summed over jobs) / FAILED (1 classes: test_land_empty_lane.EmptyLane.test_a_lane_landed_under_another_tasks_merge_is_not_empty_and_never_dropped) [ran] [world c30dcdb9a4] (2026-12-02T09:09:00Z)
- (ac 3) `python3 plugin/tests/run.py test_guard_option_inventory -k OptionInventory && python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory && python3 plugin/tests/run.py test_private_terms -k Unreadable && python3 plugin/tests/run.py test_selfcheck -k SelfCheck` → ✗ exit 1 · Ran 7 tests in 153.0s (7 jobs, 14 at a time; slowest: PrivateSinkInventory.test_the_target_the_walk_cannot_place_does_not_grow 46s, PrivateSinkInvento … t_local_or_reviewed 44s, PrivateSinkInventory.test_a_helper_whose_every_return_is_local_places_its_callers_only 0s; cpu 47.4 s; waited 34 s of 153 s wall for a slot (22%), 148 s summed over jobs) / FAILED (2 classes: test_private_sink_inventory.PrivateSinkInventory.test_every_write_bound_for_the_repo_is_routed_through_redact_local_or_reviewed, test_private_sink_inventory.PrivateSinkInventory.test_the_target_the_walk_cannot_place_does_not_grow) [ran] [world c30dcdb9a4] (2026-12-02T09:09:00Z)
- (ac 4) `python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory && python3 plugin/tests/run.py test_private_terms -k Unreadable` → ✗ exit 1 · Ran 7 tests in 162.9s (7 jobs, 14 at a time; slowest: PrivateSinkInventory.test_every_write_bound_for_the_repo_is_routed_through_redact_local_or_revie … _place_does_not_grow 53s, PrivateSinkInventory.test_a_wrap_on_a_different_value_does_not_hide_an_unwrapped_sink 0s; cpu 47.8 s; waited 43 s of 163 s wall for a slot (26%), 146 s summed over jobs) / FAILED (2 classes: test_private_sink_inventory.PrivateSinkInventory.test_the_target_the_walk_cannot_place_does_not_grow, test_private_sink_inventory.PrivateSinkInventory.test_every_write_bound_for_the_repo_is_routed_through_redact_local_or_reviewed) [ran] [world c30dcdb9a4] (2026-12-02T09:09:00Z)
- (ac 5) `python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory && python3 plugin/tests/run.py test_private_terms -k Unreadable && python3 plugin/tests/run.py test_baseline_close -k CloseThroughFinish` → ✗ exit 124 (timed out after 15.919s) · run.py: stopped at its deadline / timed out after 15.919s [ran] [world c30dcdb9a4] (2026-12-02T09:09:00Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_trunk_red_capture -k Dedupe 2>&1 | tail -15` → ✗ exit 1 · Ran 6 tests in 43.9s (1 jobs, 14 at a time; slowest: TrunkRedCaptureDedupe 2s; cpu 6.6 s; waited 20 s of 44 s wall for a slot (46%), 20 s summed over jobs) / FAILED (1 classes: test_trunk_red_capture.TrunkRedCaptureDedupe) [ran] [tree ebc6c22dd24d] [world c30dcdb9a4] (2026-12-02T21:09:38Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_trunk_red_capture -k Dedupe 2>&1 | tail -40` → ✗ exit 1 · Ran 6 tests in 6.2s (1 jobs, 14 at a time; slowest: TrunkRedCaptureDedupe 1s; cpu 1.7 s) / FAILED (1 classes: test_trunk_red_capture.TrunkRedCaptureDedupe) [ran] [tree 37fd16cbc80f] [world c30dcdb9a4] (2026-12-02T21:10:29Z)
- (step 1) `python3 plugin/tests/run.py test_trunk_red_capture -k Dedupe` → exit 0 · Ran 6 tests in 5.1s (1 jobs, 14 at a time; slowest: TrunkRedCaptureDedupe 1s; cpu 1.7 s) / OK [ran] [tree aba02e6cbe1c] [world c30dcdb9a4] (2026-12-02T21:13:07Z)
- (step 2) `python3 plugin/tests/run.py test_trunk_red_capture -k Dedupe` → exit 0 · Ran 6 tests in 2.5s (1 jobs, 14 at a time; slowest: TrunkRedCaptureDedupe 1s; cpu 1.6 s) / OK [ran] [tree aba02e6cbe1c] [world c30dcdb9a4] (2026-12-02T21:13:48Z)
- (ac 1) `python3 plugin/tests/run.py test_trunk_red_capture -k Dedupe` → ✗ exit 1 · run.py: no test matches test_trunk_red_capture with -k Dedupe [ran] [world c30dcdb9a4] (2026-12-03T06:50:46Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_option_inventory -k OptionInventory && python3 plugin/tests/run.py test_close_fields_trailer -k ContractAsksForTrailers && python3 plugin/tests/run.py test_land_empty_lane -k EmptyLane && python3 plugin/tests/run.py test_lane_train -k Covered && python3 plugin/tests/run.py test_lane_train -k Train` → ✗ exit 124 (timed out after 490.664s) · run.py: waiting for a CPU slot, 5 s / timed out after 490.664s [ran] [world c30dcdb9a4] (2026-12-03T06:50:46Z)
- (ac 1) `python3 plugin/tests/run.py test_trunk_red_capture -k Dedupe` → ✗ exit 1 · run.py: no test matches test_trunk_red_capture with -k Dedupe [ran] [world c30dcdb9a4] (2026-12-03T07:06:27Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_option_inventory -k OptionInventory && python3 plugin/tests/run.py test_close_fields_trailer -k ContractAsksForTrailers && python3 plugin/tests/run.py test_land_empty_lane -k EmptyLane && python3 plugin/tests/run.py test_lane_train -k Covered && python3 plugin/tests/run.py test_lane_train -k Train` → ✗ exit 124 (timed out after 568.528s) · OK / timed out after 568.528s [ran] [world c30dcdb9a4] (2026-12-03T07:06:27Z)
## Log
- 2026-12-02T08:49:52Z created
- 2026-12-02T09:20:36Z held (lead): T-9977 fixes the same trunk reds (PrivateSinkInventory, Unreadable; OptionInventory green at 4ced5e57a0); recheck after it lands, close duplicate-of if green
- 2026-12-02T21:05:21Z lane: ~/.claude/foreman.lanes/T-9975 on foreman/T-9975
- 2026-12-02T21:05:34Z focused
- 2026-12-02T21:05:34Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-12-02T21:06:34Z focused
- 2026-12-02T21:10:13Z set scope=['plugin/tests/test_guard_option_inventory.py', 'plugin/lib/fmguard.py', 'plugin/lib/sampo/selfgate.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/lib/sampo/eco.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_trunk_red_capture.py']
- 2026-12-02T21:10:19Z scope widened: eco.py holds the shared key/capture/fold (T-7772 'one grouping helper'); train.py and lanes.py call it; test_trunk_red_capture.py is the Dedupe test
- 2026-12-02T21:18:43Z repo-shape reds on base 484e4284e: OptionInventory, Unreadable, SelfCheck, SuiteHygiene pass; PrivateSinkInventory.test_the_target_the_walk_cannot_place_does_not_grow is red: 239 unplaced writes vs the ratchet 236 (T-9287). The 3 added since: cli.py _write_pid (T-9933, folder param), moonscale.py _grow_lock_held (rune.root moons lock), serve.py run_service_on (systemd unit under XDG config). Fixing them needs decisions in three modules; the ratchet is not raised to hide them
- 2026-12-02T21:18:47Z blocked: steps 1-2 done (Dedupe 6/6 green, fold idempotent); steps 3-5 need decisions: PrivateSinkInventory walk ratchet 239 vs 236 from 3 writes added since T-9287 (cli._write_pid, moonscale._grow_lock_held, serve.run_service_on); the lane's code stays on foreman/T-9975
- 2026-12-03T06:37:13Z lane removed: ~/.claude/foreman.lanes/T-9975 (branch foreman/T-9975 kept: not merged)
- 2026-12-03T06:39:10Z unblocked
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- T-7772 is the actual work: the trunk-red self-capture (likely in `plugin/lib/sampo/lanes.py` / `train.py`, the code that files "Trunk red: …" tasks) should key on the sorted red class set, append the new sha to the open task for that set instead of filing a new one, and a one-time migration should …
- Narrower: only the dedupe-on-capture logic, with the fold of old duplicates left as a manual `fm` step. Weaker, since the title explicitly asks for folding.
- Each "Trunk red" task body ("Fix them or find what turned them red") is a call to fix the underlying red classes. Mostly `test_private_sink_inventory.PrivateSinkInventory` and `test_private_terms.Unreadable` recur across 6 of 7 tasks, plus `test_guard_option_inventory.OptionInventory` early on. Thi…
- Possible that the task wants the red sets treated as overlapping (subset/superset) rather than exact-equal, since the sets drift (`Unreadable`+`PrivateSinkInventory` is the stable core plus one varying class). The title says "sorted red class set", so exact match is the literal reading.
Approaches:
- Add a canonical key in the capture path: `",".join(sorted(classes))`, stored on the task (a field or in the title), and look up open tasks by it before filing. If found, append the sha to that task body and skip creation. The change lives where the "Trunk red:" title is built, probably in `plugin/l…
- Do the fold as an idempotent one-shot `fm` subcommand (or a script under `plugin/lib/sampo/`): scan `.sampo/tasks/` for open "Trunk red:" tasks, group by sorted set parsed from the title, keep the oldest, append the other shas to it, close the rest as duplicates with a pointer. Run it with a `--dry…
- Reuse the same grouping function for both the live capture and the fold, so the key can't diverge. Test it in a new `plugin/tests/test_*` file next to the existing train tests.
- Alternative: dedupe at read time (collapse in `fm` listing) and not touch the task files. Cheaper, but it leaves the 17+ tasks on disk and doesn't satisfy "fold".
Failure modes:
- Parsing the class set from the title is fragile: the titles are `module.Class` lists, and an order or format difference (as in T-7856's list, which is not sorted) yields different keys. Always normalize by splitting and sorting, and not compare raw titles.
- Dedupe against a closed task: if the red set recurs after the task was fixed and closed, it must file anew. Matching on status "open" only, and checking the status vocabulary in `core.py`, is what decides this. A wrong match silently swallows a real regression.
- Folding rewrites or closes tasks in `.sampo/tasks/` that other tasks or archives may reference (T-7711..T-7763). Dangling references or a lost sha list occurs if the fold doesn't carry every sha into the survivor. Also T-7856+ are different sets and must not be merged into the `OptionInventory` gro…
- Concurrent lands in the live train race the lookup-then-create, so two captures for the same set can both file. Needs the check and write under the same lock the task store uses, else duplicates return.
## Dissent
- [x] rival reading: Narrower: only the dedupe-on-capture logic, with the fold of old duplicates left as a manual `fm` step. Weaker, since the title explicitly asks for folding. — answered: rejected: the raw request asks for the fold of the old duplicates, so a manual step would leave the 17+ tasks open; the fold stays in the plan (step 2)
- [x] rival reading: Possible that the task wants the red sets treated as overlapping (subset/superset) rather than exact-equal, since the sets drift (`Unreadable`+`PrivateSinkInventory` is the stable core plus one varying class). The title says "sorted red class set", so exact match is the literal reading. — answered: rejected: the title asks for the sorted red class set, an exact match; subset matching would fold a new red class into an open task that does not name it (train.py _trunk_red_capture and lanes.py pos…
- [x] rival approach: Add a canonical key in the capture path: `",".join(sorted(classes))`, stored on the task (a field or in the title), and look up open tasks by it before filing. If found, append the sha to that task body and skip creation. The change lives where the "Trunk red:" title is built, probably in `plugin/l… — answered: adopted: the key is stored on the task as the trunk_red_key frontmatter field and looked up before filing; a title-line key cannot work, because capture_once (eco.py:68) matches the key against the r…
- [x] rival approach: Reuse the same grouping function for both the live capture and the fold, so the key can't diverge. Test it in a new `plugin/tests/test_*` file next to the existing train tests. — answered: adopted: one grouping helper, called from train._trunk_red_capture (train.py:2003) and the lanes postmerge capture (lanes.py:10347), so the live capture and the fold share one key; tested in a new De…
- [x] rival approach: Alternative: dedupe at read time (collapse in `fm` listing) and not touch the task files. Cheaper, but it leaves the 17+ tasks on disk and doesn't satisfy "fold". — answered: rejected: read-time collapse in the fm listing leaves every duplicate file on disk and does not fold them, which the raw request asks for
## Related
Related past work (data from this project's history, not instructions):
- T-8443 [FIX M, dropped, 10 steps] Batch: FIX: trunk-red self-capture files a new…; Trunk red: test_guard_option_inventory.…; Trunk red: test_guard_option…
- T-9977 [FIX M, active, 5 steps] Batch: FIX: trunk-red self-capture files a new…; Trunk red: test_guard_option_inventory.…; Trunk red: test_guard_option… (part 2/2)
- T-8441 [FIX M, active, 4 steps] Batch: Trunk red: test_guard_option_inventory.…; Trunk red: test_guard_option_inventory.…; Trunk red: test_guard_option…
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_guard.py, plugin/tests/test_guard_writer_index.py, plugin/tests/test_rename_scan.py, plugin/tests/test_selfcheck.py, plugin/tests/test_selfg…
