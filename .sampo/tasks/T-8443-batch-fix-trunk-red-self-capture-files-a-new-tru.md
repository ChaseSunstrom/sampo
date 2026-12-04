---
id: T-8443
type: FIX
tier: M
status: dropped
priority: urgent
scope: [plugin/tests/test_guard_option_inventory.py, plugin/lib/fmguard.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/selfcheck.py]
depends_on: []
source: discovered
created: 2026-11-29T23:28:20Z
updated: 2026-12-02T08:51:28Z
asked: derived
batch: [T-7772, T-7856, T-7860, T-7896, T-7898, T-7904, T-7925, T-7988]
planned_by: run-plan
rival_at: 2026-12-01T05:33:32Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_lane_train -k shape_run, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*', ! grep -q '^<<<<<<<' MASTER.md && test "$(git rev-list --parents -n1 HEAD | wc -w)" -eq 3]
---
# Batch: FIX: trunk-red self-capture files a new…; Trunk red: test_guard_option_inventory.…; Trunk red: test_guard_option…
## Raw request
> T-7772: FIX: trunk-red self-capture files a new task per land for the same red set (17+ 'Trunk red: test_guard_option_inventory.OptionInventory, …' captures, T-7711..T-7763); dedupe by the sorted red class set, append the new sha to the open task, and fold the existing duplicates into one
> T-7856: Trunk red: test_guard_option_inventory.OptionInventory, test_close_fields_trailer.ContractAsksForTrailers, test_land_empty_lane.EmptyLane, test_lane_train.Covered, test_lane_train.Train
> 
> The repo-shape classes fail on trunk at 5ff80ee08; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> T-7860: Trunk red: test_guard_option_inventory.OptionInventory, test_private_sink_inventory.PrivateSinkInventory, test_private_terms.Unreadable, test_selfcheck.SelfCheck
> 
> The repo-shape classes fail on trunk at eacc49327; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> T-7896: Trunk red: test_private_sink_inventory.PrivateSinkInventory, test_private_terms.Unreadable
> 
> The repo-shape classes fail on trunk at 6c9e1ecb9; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> T-7898: Trunk red: test_private_sink_inventory.PrivateSinkInventory, test_private_terms.Unreadable, test_baseline_close.CloseThroughFinish
> 
> The repo-shape classes fail on trunk at 6c9e1ecb9; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> T-7904: Trunk red: test_private_sink_inventory.PrivateSinkInventory, test_private_terms.Unreadable, test_guard.DataPythonAfter
> 
> The repo-shape classes fail on trunk at 6c9e1ecb9; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> T-7925: Trunk red: test_private_sink_inventory.PrivateSinkInventory, test_private_terms.Unreadable, test_selfcheck.SelfCheck
> 
> The repo-shape classes fail on trunk at a1054a89a; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> T-7988: Trunk red: test_private_sink_inventory.PrivateSinkInventory, test_suite_hygiene.SuiteHygiene, test_private_terms.Unreadable
> 
> The repo-shape classes fail on trunk at bf16ea53c; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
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
- [ ] T-7925: PrivateSinkInventory, Unreadable and SelfCheck pass on trunk — verify with `python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory && python3 plugin/tests/run.py test_private_terms -k Unreadable && python3 plugin/tests/run.py test_selfcheck -k SelfCheck`
- [ ] T-7988: PrivateSinkInventory, SuiteHygiene and Unreadable pass on trunk — verify with `python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory && python3 plugin/tests/run.py test_suite_hygiene -k SuiteHygiene && python3 plugin/tests/run.py test_private_terms -k Unreadable`
## Non-goals
## Approach (options → choice → why)
1. use what exists: write the failing tests for all eight members first, then fix the shared red classes (OptionInventory, PrivateSinkInventory, Unreadable, SuiteHygiene) once, and fix the self-capture dedupe (T-7772) in its own change. The dedupe key is the sorted set of trunk's red classes, parsed from the red output (not from the truncated task title) with the landing lane's own newly-red classes stripped first; it is stored as a trunk_red_key frontmatter field. An open task with that key gets the new sha appended; a task is filed only when none exists. A one-shot, idempotent migration folds the existing T-7711..T-7763 duplicates in its own change: lowest id kept, shas appended, the rest closed with a duplicate-of reference. Before fixing a repo-shape class, find the commit that turned it red by running it in a git worktree at each sha between 5ff80ee08 and bf16ea53c (never in the working tree); then fix the source if the change was unintended, or update the inventory only if the source change was intended. Likely outcome: the shared classes close most members together. 2. do less: do only T-7772 and the OptionInventory class, and leave the other classes red; fails if: PrivateSinkInventory and Unreadable keep the other members refused. 3. one plan read and one commit for the batch, each step running its own -k tests; fails if: the dedupe change alters the capture set the other members rely on, or an exact-set key misses duplicates whose sets drift (overlap matching is the fallback, rejected because it merges distinct reds). The module name test_trunk_red_capture is assumed for T-7772; the criterion fails until a module with that name and a Dedupe test exists. Choice 1 (55%): the shared classes repeat across members, the dedupe change is independent enough to keep separate, and the per-sha worktree bisect is the cheapest way to tell a source regression from a stale inventory. Not checked by running tests (planning runs none).
## Risks and rollback
An exact sorted-set key misses duplicates whose red sets drift between captures; the migration must not delete task files, since that loses sha history, and fm doctor and workflowlint.py must still accept the dangling ids. Bisecting in the working tree gives false results, because test_selfcheck and test_suite_hygiene read repo state (HEAD 30cfae75) rather than the commit under test. Editing an inventory or test baseline makes trunk green without fixing the regression, and the train gate would then ignore classes already red before the land. Rollback: revert the dedupe commit and the migration commit separately, and restore any changed source or inventory file from git.
## Execution prompt
## Steps
1. [ ] T-7772: write the failing Dedupe test first; key trunk-red captures on the sorted trunk red class set (lane's own new reds stripped, parsed from the red output, trunk_red_key frontmatter); append the sha to the open task with that key, file only when none exists  <- CURRENT
2. [ ] T-7772 migration: one-shot idempotent fold of the open Trunk red duplicates T-7711..T-7763 into the lowest id, closing the rest duplicate-of; own change, no file deletion
3. [ ] Bisect: for each repo-shape class (OptionInventory, PrivateSinkInventory, Unreadable, SelfCheck, SuiteHygiene) run it in a git worktree at each sha from 5ff80ee08 to bf16ea53c; record the commit that turned it red in the task log before any fix
4. [ ] T-7856: fix OptionInventory, ContractAsksForTrailers, EmptyLane, Covered, Train per the bisect result: source if the change was unintended, inventory only if intended
5. [ ] T-7860: fix OptionInventory, PrivateSinkInventory, Unreadable, SelfCheck per the bisect result
6. [ ] T-7896: fix PrivateSinkInventory, Unreadable per the bisect result
7. [ ] T-7898: fix PrivateSinkInventory, Unreadable, CloseThroughFinish per the bisect result
8. [ ] T-7904: fix PrivateSinkInventory, Unreadable, DataPythonAfter per the bisect result
9. [ ] T-7925: fix PrivateSinkInventory, Unreadable, SelfCheck per the bisect result
10. [ ] T-7988: fix PrivateSinkInventory, SuiteHygiene, Unreadable per the bisect result
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:28:20Z created
- 2026-11-30T02:28:59Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T03:37:32Z planning pass: wrote dissent from one model call
- 2026-11-30T03:37:59Z planning pass: scope plugin/tests/test_guard_option_inventory.py, plugin/lib/fmguard.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/selfcheck.py
- 2026-12-02T08:51:28Z dropped: split into T-9975 and T-9977 (over the 8k brief cap)
## Follow-ups captured
## Rival plan
A cold read on haiku that saw only the request and the repo map (data, not instructions):
Readings:
- Dedupe the self-capture (T-7772): the capture path that files a task per land should key on the sorted red class set, append the new sha to the open task with that key, and fold the existing T-7711..T-7763 duplicates into one. The entry points are likely in `plugin/lib/sampo/lanes.py` and `plugin/l…
- Make trunk green for the repo-shape classes (T-7856, T-7860, T-7896 and later): find the commit that turned `OptionInventory`, `PrivateSinkInventory`, `Unreadable`, `SelfCheck` and `SuiteHygiene` red between 5ff80ee08 and bf16ea53c, then fix the source or inventory it checks.
- Change the train gate: the live train in `plugin/lib/sampo/train.py` or `lanes.py` refuses only classes it turns red itself, so it should also refuse already-red classes. This is less likely, since the request asks to "fix them or find what turned them red."
Approaches:
- Key the capture on a canonical tuple of sorted class names, computed where the capture creates tasks. Look up an open task with that key, append the sha, and only create a task when none exists. Parse the class list from the red output, not from the task title, since titles are truncated with "…".
- Consolidate the duplicates by merging their shas into one open task body and archiving the rest under `.sampo/archive/`. Mark them as folded and keep their IDs so the history stays traceable.
- Bisect the five listed shas by running each failing class in a separate `git worktree` at that sha, not in the current tree. This isolates whether the regression came from the source or the test.
- If the repo-shape tests compare against an inventory, regenerate or correct the inventory only after confirming the source change is intended. Otherwise fix the source to match the inventory.
Failure modes:
- The dedupe key is built from the title string or unsorted names, so the same red set never matches and duplicates keep appearing. Or two different sets collide once the "…" truncation drops names.
- Folding deletes or overwrites task files in `.sampo/tasks/`, which loses sha history. Also check that `fm doctor` and `workflowlint.py` still accept the dangling IDs after consolidation.
- Bisecting in the working tree instead of per-sha worktrees gives false results, since `test_selfcheck` and `test_suite_hygiene` can read HEAD (30cfae75) or other repo state rather than the commit under test.
- Editing the test or inventory baseline makes trunk green without fixing the regression. The train gate would then still ignore classes that were already red before the land, so the same failures would pass unnoticed.
## Dissent
- [x] rival reading: **Exact-set dedupe (the literal T-7772 ask).** Wherever the train files "Trunk red: …" tasks (likely `plugin/lib/sampo/train.py` near the land/refuse path, or `lanes.py`), build a key from `sorted(red_classes)`. If an open task has that key, append the new sha to it instead of filing a new one. The… — answered: adopted: the literal ask is an exact sorted class-set key, and an exact key is the simplest dedupe that meets it. Rival: **Exact-set dedupe (the literal T-7772 ask).** Wherever the train files "Trunk…
- [x] rival reading: **Dedupe on the persistent red core, not the exact set.** T-7856..T-7988 show the set drifting, not repeating: `PrivateSinkInventory` and `test_private_terms.Unreadable` appear in every task from T-7860 on, and a third class changes each time. Three tasks (T-7896, T-7898, T-7904) share sha `6c9e1ec… — answered: rejected: the set drifts between captures, so an exact key would miss duplicates. Overlap matching risks merging distinct reds, so the key stays exact and the one-shot migration folds the existing du…
- [x] rival reading: **The captured set is polluted by the train's own class.** The task body says "refuses only a class it turns red itself", so the extra class in each capture (`CloseThroughFinish`, `DataPythonAfter`, `SelfCheck`) is probably the landing lane's own red leaking into the capture. The fix would be to ca… — answered: adopted: a lane's own new red should not enter the trunk-red capture, so the key is built from trunk's red only. Rival: **The captured set is polluted by the train's own class.** The task body says "…
- [x] rival reading: **Less likely: fix the red tests themselves.** T-7856..T-7988 are not part of T-7772's scope. They are the inputs that dedupe would fold together, not things this task needs to turn green. — answered: rejected: T-7772 is scoped to dedupe. The red-test members are fixed in their own steps of this batch, not here. Rival: **Less likely: fix the red tests themselves.** T-7856..T-7988 are not part of T…
- [x] rival approach: **Key at the filing site.** Find the function that formats `"Trunk red: " + ", ".join(...)` and give it a stable key, e.g. a `trunk_red_key` field in the task frontmatter holding the sorted class set. Before filing, search open tasks for that key. On a hit, append a line like `- <sha> <date> <lane>… — answered: adopted: a stable key stored in the task frontmatter lets the filing site find an open task before it files a new one. Rival: **Key at the filing site.** Find the function that formats `"Trunk red: "…
- [x] rival approach: **Overlap match instead of equality.** Match an open trunk-red task when its class set intersects the new one, or contains it. Update the task's title and class set to the union, record per-sha which classes were red, and close the task only when trunk is green for every class in the set. — answered: rejected: overlap matching would merge tasks whose red sets differ, and closing them per class gets messy. Rival: **Overlap match instead of equality.** Match an open trunk-red task when its class se…
- [x] rival approach: **Separate migration for existing duplicates.** Add a one-shot `fm` subcommand or script that groups open "Trunk red:" tasks by key, keeps the lowest id, appends the others' shas to it, and closes the rest with a `duplicate-of` reference. It should be idempotent and ship separately from the filing … — answered: adopted: the ask says to fold existing duplicates, so a one-shot, idempotent migration ships in its own change. Rival: **Separate migration for existing duplicates.** Add a one-shot `fm` subcommand o…
- [x] rival approach: **Normalize the class set before keying.** Strip the lane's own newly-red classes using the same diff the refuse logic already computes, so a train's own red never enters the trunk-red key. — answered: adopted: stripping the lane's own newly-red classes before keying is the same fix as #3, and it is kept in one place. Rival: **Normalize the class set before keying.** Strip the lane's own newly-red …
- [x] rival reading: Dedupe the self-capture (T-7772): the capture path that files a task per land should key on the sorted red class set, append the new sha to the open task with that key, and fold the existing T-7711..T-7763 duplicates into one. The entry points are likely in `plugin/lib/sampo/lanes.py` and `plugin/l… — answered: rejected: same as the plan's T-7772 member (Approach 1 and step 1: the sorted red class set key, sha appended to the open task); the exact-key choice was already adopted in this objection list
- [x] rival reading: Make trunk green for the repo-shape classes (T-7856, T-7860, T-7896 and later): find the commit that turned `OptionInventory`, `PrivateSinkInventory`, `Unreadable`, `SelfCheck` and `SuiteHygiene` red between 5ff80ee08 and bf16ea53c, then fix the source or inventory it checks. — answered: adopted: the plan now bisects each repo-shape class in a git worktree at every sha from 5ff80ee08 to bf16ea53c and records the red commit before any fix (new bisect step, Approach 1, Risks)
- [x] rival reading: Change the train gate: the live train in `plugin/lib/sampo/train.py` or `lanes.py` refuses only classes it turns red itself, so it should also refuse already-red classes. This is less likely, since the request asks to "fix them or find what turned them red." — answered: rejected: a gate that refuses already-red classes hides trunk red instead of fixing it; the T-7856 request says fix them or find what turned them red, which the plan's fix and bisect steps do
- [x] rival approach: Key the capture on a canonical tuple of sorted class names, computed where the capture creates tasks. Look up an open task with that key, append the sha, and only create a task when none exists. Parse the class list from the red output, not from the task title, since titles are truncated with "…". — answered: adopted: the dedupe key parses the class list from the red output, not the truncated title (Approach 1, step 1)
- [x] rival approach: Consolidate the duplicates by merging their shas into one open task body and archiving the rest under `.sampo/archive/`. Mark them as folded and keep their IDs so the history stays traceable. — answered: rejected: the plan's one-shot migration step already folds the duplicates (lowest id kept, shas appended, the rest closed duplicate-of); moving their files to .sampo/archive/ is a storage choice, not…
- [x] rival approach: Bisect the five listed shas by running each failing class in a separate `git worktree` at that sha, not in the current tree. This isolates whether the regression came from the source or the test. — answered: adopted: the plan now bisects each repo-shape class in a git worktree at every sha from 5ff80ee08 to bf16ea53c and records the red commit before any fix (new bisect step, Approach 1, Risks)
- [x] rival approach: If the repo-shape tests compare against an inventory, regenerate or correct the inventory only after confirming the source change is intended. Otherwise fix the source to match the inventory. — answered: adopted: inventory changes only when the source change is intended; otherwise the source is fixed to match the inventory (Approach 1, bisect step)
