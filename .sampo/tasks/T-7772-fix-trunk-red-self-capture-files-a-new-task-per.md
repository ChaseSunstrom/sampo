---
id: T-7772
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T22:22:52Z
updated: 2026-12-03T15:40:42Z
asked: derived
inferred_deps: [T-7711]
inferred_why: T-7711: named in its request
rival_at: 2026-12-03T15:40:21Z
rival_split: true
---
# FIX: trunk-red self-capture files a new task per land for the same red set (17+ 'Trunk…
## Raw request
> FIX: trunk-red self-capture files a new task per land for the same red set (17+ 'Trunk red: test_guard_option_inventory.OptionInventory, …' captures, T-7711..T-7763); dedupe by the sorted red class set, append the new sha to the open task, and fold the existing duplicates into one
## Interpretation
Reading 1 (chosen): trunk-red filing (eco.trunk_red_file, called from train._trunk_red_capture and lanes.pm_inherited and the semantic path) keys on the repo, not on the exact class set: while a trunk-red FIX is open, a call with a different or larger class set appends the new classes to that task's trunk_red meta and trunk_red_classes (and its per-class criteria and scope) and logs the sha instead of filing a new task; when the base head is green the open task is dropped (closed as no longer red). Also fold the existing open duplicates once, idempotently. Reading 2 (ruled out): dedupe only on an identical sorted class set, as the T-7772 request words it, because the evidence is that the class set changes between lands (23 tasks for one identical set in 10 h but 112 sharing only part of a set), so an exact-set key still files a new task each time the set drifts.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A trunk-red filing with a changed or larger class set while one trunk-red FIX is open updates that task's trunk_red meta and files no new task — verify with `python3 plugin/tests/run.py test_trunk_red_capture -k OneTask`
- [ ] A green base head closes the open trunk-red task (dropped, logged) and a user brief quoting a Trunk red line is never folded or dropped — verify with `python3 plugin/tests/run.py test_trunk_red_capture -k GreenDrop`
- [ ] The existing trunk-red callers (train, lanes) and capture tests still pass — verify with `python3 plugin/tests/run.py test_trunk_red_capture`
## Non-goals
## Approach (options → choice → why)
Option 1: key on the repo in trunk_red_file: find the oldest open trigger=trunk-red task, merge classes into its meta (sorted union), extend its plan/scope/criteria through trunk_red_plan, log the sha; file only when none is open; add an auto-drop when the base run is green (train.py and the post-merge verify call it). likely outcome: one standing task, repair faster, 100+ duplicates stop. Option 2: use-what-exists: keep capture_once's key on the sorted set and only widen the fold (trunk_red_fold events) to merge subsets afterwards; likely outcome: still files a task per drifted set and cleans up after, so churn stays. Option 3: do-less: only fold existing duplicates with a one-shot migration; fails if: new lands keep filing a new task per changed set the next hour. Option 4: reuse the open-owner check lanes.pm_inherited already has (a subset of an open task's trunk_red) everywhere and extend it to supersets; fails if: a superset still files a second task and an unrelated user brief quoting a Trunk red line gets folded (the 2026-12-02 decision: fold only when both briefs are trunk-red by source). Choice 1 (75%): one place (trunk_red_file) so the three callers cannot diverge, and a repo-wide key is what the data asks for. Note: lane branch foreman/T-9975 (commit 239b611729, kept) holds partial exact-set Dedupe work and a Dedupe test class in test_trunk_red_capture.py; read it and reuse what fits, do not merge that branch.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the failing OneTask and GreenDrop tests in plugin/tests/test_trunk_red_capture.py first (changed set, larger set, same set twice, closed task then new red files a new one, user brief untouched)  <- CURRENT
2. [ ] Key eco.trunk_red_file on the repo: merge classes into the open trunk-red task's meta, plan, scope and criteria, log the sha; file only when none is open; scope plugin/lib/sampo/eco.py, lanes.py, train.py
3. [ ] Auto-drop the open trunk-red task when the base head's red set is empty, and add an idempotent one-shot fold of existing open trunk-red duplicates into the oldest, closed duplicate-of
4. [ ] Run test_trunk_red_capture, test_lanes and test_lane_train affected tests, then the gates once at close
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_trunk_red_capture -k OneTask` → ✗ exit 1 · run.py: no test matches test_trunk_red_capture with -k OneTask [ran] [world c30dcdb9a4] (2026-12-03T15:40:42Z)
- (ac 2) `python3 plugin/tests/run.py test_trunk_red_capture -k GreenDrop` → ✗ exit 1 · run.py: no test matches test_trunk_red_capture with -k GreenDrop [ran] [world c30dcdb9a4] (2026-12-03T15:40:42Z)
## Log
- 2026-11-28T22:22:52Z created
- 2026-11-29T23:28:20Z batched into T-8443
- 2026-12-02T08:51:30Z unbatched: T-8443 was dropped
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Most likely: `plugin/lib/sampo/lanes.py` or `plugin/lib/sampo/hooks.py` implements the `trunk-red` self-capture lane: each `land` event writes a `.sampo/tasks/` task from the red test summary, using SHA/event as identity, so repeated lands for the same red class set make `T-7711..T-7763`.
- `plugin/lib/fmguard.py` may be the producer of the red set: guard captures failing `test_guard_option_inventory.OptionInventory` classes and calls the task writer; the dedupe key should be computed from the guard payload, not from the displayed title.
- The request may be split: future code must stop per-land task creation, and existing `T-7711..T-7763` task files in `.sampo/tasks/` must be folded into one canonical open task now.
- Less likely: this is only a listing/UI problem in `mods/foreman-ui` or `plugin/templates/web/index.html` showing duplicate `Trunk red` captures, with the task store already containing multiple task IDs.
Approaches:
- Add a canonical key function, e.g. `red_class_set_key()`, in `plugin/lib/sampo/core.py` that parses the full red class list from the capture payload, sorts and normalizes it, and stores it on the task as `red_key`.
- Change the trunk-red self-capture path in `plugin/lib/sampo/lanes.py` / `plugin/lib/sampo/hooks.py` to call `find_open_task(red_key)` before creating a task; if found, append the new `sha` to the open task's `sha` / `shas` history and update `last_seen`, otherwise create one task with `red_key`.
- Add a fold routine, e.g. `fold_trunk_red_duplicates()` in `plugin/lib/fmcli.py` or `plugin/lib/sampo/core.py`, that scans `.sampo/tasks/` for `Trunk red:` tasks, groups them by `red_class_set_key()`, keeps one oldest/open canonical task, merges duplicate `sha`/commit data, and marks the rest `folde…
- Drive the fold through the existing replay/doctor surface, e.g. `fm replay` or `fm doctor`, so the recorded `T-7711..T-7763` stream is re-processed by the same open-task lookup and the resulting `.sampo/tasks/` state is one task containing all shas.
Failure modes:
- If `red_class_set_key()` is built from the truncated title `Trunk red: …` in `plugin/lib/sampo/hooks.py`, the key is incomplete; duplicates survive because different captures have hidden classes. Use the original capture payload or persist the full red set when first writing the task.
- If open-task lookup only checks `state == open` in `.sampo/tasks/`, it can pick the wrong task or miss closed duplicates; the fold must group all non-archived duplicates for the same `red_key` and canonicalize one.
- If the fold only rewrites task titles or IDs without `folded_into` / `superseded_by`, stale `T-7711..T-7763` references remain in `plugin/lib/sampo/lanes.py`, `mods/foreman-ui`, and `fm replay` indexes.
- If concurrent `land` hooks run while the first task is being written, `plugin/lib/sampo/hooks.py` can race with task-store updates in `plugin/lib/sampo/core.py`; two lands for the same `red_key` can create separate tasks before either index is visible.
## Dissent
- [x] rival reading: `plugin/lib/fmguard.py` may be the producer of the red set: guard captures failing `test_guard_option_inventory.OptionInventory` classes and calls the task writer; the dedupe key should be computed from the guard payload, not from the displayed title. — answered: rejected: the producer is eco.trunk_red_file, shared by train._trunk_red_capture and lanes.pm_inherited and the semantic path (not fmguard, hooks or the UI), so the repo key lives there. The key is t…
- [x] rival reading: The request may be split: future code must stop per-land task creation, and existing `T-7711..T-7763` task files in `.sampo/tasks/` must be folded into one canonical open task now. — answered: rejected: the producer is eco.trunk_red_file, shared by train._trunk_red_capture and lanes.pm_inherited and the semantic path (not fmguard, hooks or the UI), so the repo key lives there. The key is t…
- [x] rival reading: Less likely: this is only a listing/UI problem in `mods/foreman-ui` or `plugin/templates/web/index.html` showing duplicate `Trunk red` captures, with the task store already containing multiple task IDs. — answered: rejected: the producer is eco.trunk_red_file, shared by train._trunk_red_capture and lanes.pm_inherited and the semantic path (not fmguard, hooks or the UI), so the repo key lives there. The key is t…
- [x] rival approach: Add a canonical key function, e.g. `red_class_set_key()`, in `plugin/lib/sampo/core.py` that parses the full red class list from the capture payload, sorts and normalizes it, and stores it on the task as `red_key`. — answered: rejected: the producer is eco.trunk_red_file, shared by train._trunk_red_capture and lanes.pm_inherited and the semantic path (not fmguard, hooks or the UI), so the repo key lives there. The key is t…
- [x] rival approach: Change the trunk-red self-capture path in `plugin/lib/sampo/lanes.py` / `plugin/lib/sampo/hooks.py` to call `find_open_task(red_key)` before creating a task; if found, append the new `sha` to the open task's `sha` / `shas` history and update `last_seen`, otherwise create one task with `red_key`. — answered: rejected: the producer is eco.trunk_red_file, shared by train._trunk_red_capture and lanes.pm_inherited and the semantic path (not fmguard, hooks or the UI), so the repo key lives there. The key is t…
- [x] rival approach: Drive the fold through the existing replay/doctor surface, e.g. `fm replay` or `fm doctor`, so the recorded `T-7711..T-7763` stream is re-processed by the same open-task lookup and the resulting `.sampo/tasks/` state is one task containing all shas. — answered: rejected: the producer is eco.trunk_red_file, shared by train._trunk_red_capture and lanes.pm_inherited and the semantic path (not fmguard, hooks or the UI), so the repo key lives there. The key is t…
