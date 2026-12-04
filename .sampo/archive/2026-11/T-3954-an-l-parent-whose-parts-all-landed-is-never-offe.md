---
id: T-3954
type: FIX
tier: M
status: done
priority: normal
scope: [docs/map/files-lib-3.md, plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, plugin/tests/test_lane_land.py, plugin/tests/test_split.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-08T17:15:26Z
updated: 2026-11-11T08:56:33Z
builder_model: sonnet
predict_minutes: 13
predict_attempts: 1
plan0_at: 2026-11-08T18:34:30Z
plan0_scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, plugin/tests/test_split.py, plugin/tests/test_lane_train.py]
builder_returned: 2026-11-08T19:00:20Z
inferred_deps: [T-3245, T-3853]
inferred_why: T-3245: named in its request; T-3853: named in its request
recoveries: [merge_conflict@2026-11-09T05:27:05Z]
lane_branch: foreman/T-3954
base: 43adbd0956a3ab1a772fd703eeb604f768cabc89
base_tree: 4967811cda0aacfbfde1e07cdf4a372c9180c3f9
verified: strong
unproven: [docs]
lane_stop: conflict 2026-11-09T09:30:59Z
lane_stop_tip: 221efe3f4b97664461b9cba4f4639e635d4a3c9d
---
# A parent whose parts all closed is named ready by next and closed by the land
## Raw request
> An L parent whose parts all landed is never offered for close: T-3245 (the user's README ask) sat 68 h planned after its parts T-3247, T-3248 and T-3853 merged, because L stays in the main thread and the main thread is kept task-free for the land. sampo next and the drive should name 'parent ready: its parts are done' and the land's close pass should close a parent whose children closed and whose criteria verify
## Interpretation
Reading 1: a parent is an open planned task whose parts are closed: either children carrying meta parent (split.open_children) or its depends_on list (T-3245 depends on T-3247, T-3248, T-3163, all done). Add one helper that names such parents, say it in next_for ('parent ready: its parts are done'), and let the land's close pass run _close on it. Reading 2 (ruled out): only meta parent children, because T-3245 uses depends_on and would stay missed.
## Assumptions (confidence)
## Acceptance criteria
- [x] ready_parents names an open planned task whose depends_on are all closed (or whose meta-parent children are all closed) and nothing else — verify with `python3 plugin/tests/run.py test_split`
- [x] next_for text says 'parent ready' and the parts for such a task — verify with `python3 plugin/tests/run.py test_split`
- [x] the land's close pass hands a ready parent to _close, a refused one lands in the hand list with its reason — verify with `python3 plugin/tests/run.py test_lane_land test_lane_train`
## Non-goals
No automatic reviewer pass for the parent, no change to how split makes children, and no new parent field.
## Approach (options → choice → why)
1) do less: only the next_for line naming the parent. fails if: the drive never sees the land close pass, so the parent still waits for a hand close. likely outcome: offered but still manual. 2) use what exists: a core.ready_parents(briefs) beside split.open_children and core._deps; next_for appends the line beside the done/merge hint; train.land feeds ready parents to its close(ids) closure so _close (audits, Close fields, task finish runs the criteria) decides, a refusal lands in the hand list. fails if: a parent lacks Close fields or audits, then it is left for hand close with that reason, which is the intended outcome. 3) full: auto-run the criteria and a reviewer for the parent. fails if: a reviewer pass is spent on every ready parent. Choice 2 (85%): reuses the existing close gate, so a parent closes only on verified criteria; Reading 2 ruled out since it misses the real case.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, docs/map/files-lib-3.md, plugin/tests/test_core.py, plugin/tests/test_cli.py, plugin/lib/sampo/hooks.py; past FIXes T-2839, T-2866, T-2951, T-2988, T-3189.
## Execution prompt
Files: plugin/lib/sampo/core.py (_deps, next_for ~5029 where the finished-lanes hint is added), plugin/lib/sampo/split.py open_children (the meta-parent pattern), plugin/lib/sampo/train.py (land, the close(ids) closure ~730 and _close ~834). Tests first: plugin/tests/test_split.py for ready_parents and the next line, plugin/tests/test_lane_train.py for the land handing it to _close (stub _close as that file's other tests do). Pattern: copy how train.land computes 'landed' and passes it to close. Keep the new helper small; a parent with no parts is never ready.
## Steps
1. [x] Red first in plugin/tests/test_split.py: three briefs (a parent depending on two done parts, a parent with one open part, a plain task); assert core.ready_parents returns only the first and c.next_for action mentions 'parent ready'
2. [x] plugin/lib/sampo/core.py: add ready_parents(briefs) beside _deps (status planned, tier any, parts from depends_on plus meta parent children, all in CLOSED with status done); in next_for add the 'parent ready: its parts are done (ids): sampo focus ID, then sampo task finish' line after the lane merge hint
3. [x] Red then green in plugin/tests/test_lane_train.py plus plugin/lib/sampo/train.py land(): after the lane closes, call close() on ready parents not already closed (copy how landed ids reach close(ids)); a parent refused by _close goes to hand with its reason
## Resume here
## Docs impact
none: internal next and land behaviour, no user-facing doc names it
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_split 2>&1 | tail -15` → ✗ exit 1 · Ran 5 tests in 112.0s (4 jobs, 16 at a time; slowest: Capsule 2s, AuditPrep 1s, ReadyParents 1s; cpu 8.4 s); 6 more green in the cache / FAILED (1 classes: test_split.ReadyParents) [ran] [tree 36d42d47c046] [world 3c28630d6b] (2026-11-08T18:37:23Z)
- (ac 2) `python3 plugin/tests/run.py test_split 2>&1 | tail -15` → ✗ exit 1 · Ran 5 tests in 112.0s (4 jobs, 16 at a time; slowest: Capsule 2s, AuditPrep 1s, ReadyParents 1s; cpu 8.4 s); 6 more green in the cache / FAILED (1 classes: test_split.ReadyParents) [ran] [tree 36d42d47c046] [world 3c28630d6b] (2026-11-08T18:37:23Z)
- (ac 1) `python3 plugin/tests/run.py test_split 2>&1 | grep -v "^$\|Warning" | tail -15` → exit 0 · Ran 9 tests in 86.1s (6 jobs, 16 at a time; slowest: AuditPrep 2s, Splits 1s, Capsule 1s; cpu 7.3 s) / OK [ran] [tree 0c826ef17a65] [world 3c28630d6b] (2026-11-08T18:45:49Z)
- (ac 2) `python3 plugin/tests/run.py test_split 2>&1 | grep -v "^$\|Warning" | tail -15` → exit 0 · Ran 9 tests in 86.1s (6 jobs, 16 at a time; slowest: AuditPrep 2s, Splits 1s, Capsule 1s; cpu 7.3 s) / OK [ran] [tree 0c826ef17a65] [world 3c28630d6b] (2026-11-08T18:45:49Z)
- (step 3) `python3 plugin/tests/run.py test_split 2>&1 | grep -v "^$\|Warning" | tail -15` → exit 0 · Ran 9 tests in 86.1s (6 jobs, 16 at a time; slowest: AuditPrep 2s, Splits 1s, Capsule 1s; cpu 7.3 s) / OK [ran] [tree 0c826ef17a65] [world 3c28630d6b] (2026-11-08T18:45:49Z)
- (step 1) `python3 plugin/tests/run.py test_split` → exit 0 · Ran 2 tests in 96.1s (2 jobs, 16 at a time; slowest: AuditPrep 1s, SplitVerify 0s; cpu 2.9 s); 7 more green in the cache / OK [ran] [tree 0c826ef17a65] [world 3c28630d6b] (2026-11-08T18:50:49Z)
- (step 2) `python3 plugin/tests/run.py test_split` → exit 0 · Ran 2 tests in 17.9s (2 jobs, 16 at a time; slowest: AuditPrep 1s, SplitVerify 0s; cpu 2.7 s); 7 more green in the cache / OK [ran] [tree 0c826ef17a65] [world 3c28630d6b] (2026-11-08T18:51:08Z)
- (step 3) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 23 tests in 248.5s (18 jobs, 16 at a time; slowest: Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 5s, Land.test_first_puts_lanes_ahead_and_a_running_land_tak [ran] [tree 0c826ef17a65] [world 3c28630d6b] (2026-11-08T18:55:19Z)
- (audit intent) `read core.ready_parents, the next_for line and the land's close pass at 353f0b5ea, merged with T-3973 so the parent close runs only when the land is not restarting` → met: a planned parent whose split children (any tier) or L depends_on all closed done is named by next and offered to the land's close, which closes it on verified criteria or hands it back with the reason [tree 148dafa8f0c2] (2026-11-08T19:01:22Z)
- (audit edge) `parts dropped or missing from the loaded briefs; a non-L task after a done one; repeat lands; a parent with no lane (last=0, so the audit and Close-field checks still apply)` → changes needed: a part archived out of tasks/ reads as not done, so an old L parent is never offered; captured as a follow-up; the rest holds (dropped parts block, non-L followers are not parents, _refused_before stops repeat refusals) [tree 148dafa8f0c2] (2026-11-08T19:01:23Z)
- (audit maintainer) `one O(n) pass over briefs already loaded; one line in next_for; the land reuses close() and its hand list` → no issues [tree 148dafa8f0c2] (2026-11-08T19:01:23Z)
- (step 3) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 23 tests in 156.7s (18 jobs, 16 at a time; slowest: Land.test_a_close_gap_is_named_before_any_train_and_on_the_hand_close_line 14s, Land.test_urgent_lanes_land_first_then_performance_then_the_user [ran] [tree 148dafa8f0c2] [world 3c28630d6b] (2026-11-08T19:04:35Z)
- (ac 1) `python3 plugin/tests/run.py test_split` → exit 0 · Ran 9 tests in 18.6s (6 jobs, 16 at a time; slowest: Capsule 1s, AuditPrep 1s, ReadyParents 1s; cpu 7.0 s) / OK [ran] [tree d41ebcda833c] [world 3c28630d6b] (2026-11-09T06:23:23Z)
- (ac 2) `python3 plugin/tests/run.py test_split` → exit 0 · Ran 2 tests in 10.0s (2 jobs, 16 at a time; slowest: AuditPrep 1s, SplitVerify 0s; cpu 2.7 s); 7 more green in the cache / OK [ran] [tree d41ebcda833c] [world 3c28630d6b] (2026-11-09T06:23:33Z)
- (ac 3) `python3 plugin/tests/run.py test_lane_land test_lane_train` → exit 0 · Ran 24 tests in 155.0s (24 jobs, 16 at a time; slowest: Land.test_ships_after_each_train 9s, Land.test_first_puts_lanes_ahead_and_a_running_land_takes_them_at_its_next_train 6s, Land.test_lanes_go_thr [ran] [tree d41ebcda833c] [world 3c28630d6b] (2026-11-09T06:26:09Z)
- `python3 plugin/tests/run.py test_split` → ✗ exit 1 · Ran 5 tests in 52.7s (4 jobs, 16 at a time; slowest: Capsule 1s, AuditPrep 1s, ReadyParents 1s; cpu 8.5 s); 6 more green in the cache / FAILED (1 classes: test_split.ReadyParents) (start tree + this task's tests) [ran] [tree d41ebcda833c] [world 3c28630d6b] (2026-11-09T06:27:16Z)
- `python3 plugin/tests/run.py test_split` → exit 0 · Ran 2 tests in 12.0s (2 jobs, 16 at a time; slowest: AuditPrep 1s, SplitVerify 0s; cpu 2.2 s); 7 more green in the cache / OK [ran] [tree d41ebcda833c] [world 3c28630d6b] (2026-11-09T06:27:16Z)
- (ac 1) `python3 plugin/tests/run.py test_split` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T06:27:16Z [ran] [tree d41ebcda833c] [world 3c28630d6b] (2026-11-09T06:27:51Z)
- (ac 2) `python3 plugin/tests/run.py test_split` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T06:27:16Z [ran] [tree d41ebcda833c] [world 3c28630d6b] (2026-11-09T06:27:51Z)
- (ac 3) `python3 plugin/tests/run.py test_lane_land test_lane_train` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T06:26:09Z [ran] [tree d41ebcda833c] [world 3c28630d6b] (2026-11-09T06:27:51Z)
- (audit intent) `self: read the core.py and train.py diff on today's tree (stacked on T-3973's resolved lane): ready_parents returns each planned task whose split children (meta parent) and, for an L task only, its depends_on all closed done; a smaller task that merely follows a done one stays a queued task; next_for appends 'parent ready' with the parts (joinmore, more counted) and the focus and finish commands; the land's close pass, after the trains and only when it did not restart, hands each ready parent to close(), which closes it on verified criteria or lists it for a hand close with its reason` → the brief asks that a parent whose parts all closed is named by next and closed by the land; both hold, and a refused close keeps its reason in the hand list instead of vanishing [tree d41ebcda833c] (2026-11-09T06:27:51Z)
- (audit edge) `self: read the core.py and train.py diff on today's tree (stacked on T-3973's resolved lane): ready_parents returns each planned task whose split children (meta parent) and, for an L task only, its depends_on all closed done; a smaller task that merely follows a done one stays a queued task; next_for appends 'parent ready' with the parts (joinmore, more counted) and the focus and finish commands; the land's close pass, after the trains and only when it did not restart, hands each ready parent to close(), which closes it on verified criteria or lists it for a hand close with its reason` → a depends_on id missing from the briefs (not ready), a part dropped or blocked rather than done (not ready), a planned task with no parts (never listed), several ready parents (first named, the count of the rest shown), a land that restarts on new code (the successor closes them) [tree d41ebcda833c] (2026-11-09T06:27:51Z)
## Log
- 2026-11-08T17:15:26Z created
- 2026-11-08T18:26:23Z planned from capture
- 2026-11-08T18:34:09Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3954.builder.md
- 2026-11-08T18:34:30Z focused
- 2026-11-08T18:34:30Z predicted from its closes: 13 min, 1 attempt(s)
- 2026-11-08T18:55:16Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-08T19:54:51Z land: parked: conflicts with foreman/build: plugin/tests/test_lane_land.py
- 2026-11-09T05:27:05Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a17be0212936c9af8 removed, work kept on worktree-agent-a17be0212936c9af8 — recovery 1 of 2: merge conflict
- 2026-11-09T06:14:51Z lane: ~/.claude/foreman.lanes/T-3954 on foreman/T-3954
- 2026-11-09T06:14:55Z focused
- 2026-11-09T06:23:04Z set scope=['docs/map/files-lib-3.md', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_lane_land.py', 'plugin/tests/test_split.py', 'CHANGELOG.md']
- 2026-11-09T06:51:11Z done
- 2026-11-09T09:30:59Z land: parked: conflicts with an earlier lane in the train: plugin/tests/test_lane_land.py
- 2026-11-11T08:56:33Z lane removed: ~/.claude/foreman.lanes/T-3954 (branch foreman/T-3954 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2914 [FEATURE M, done, 3 steps] Meaning is planned, not labelled after: a user's M or L plan names each clause of their request that no criterion checks before work st…
- T-3707 [FIX L, done, 5 steps] Finish T-2742's plugin rename: the marketplace and plugin ids become sampo (sampo@sampo, sampo-ui@sampo, sampo-design@sampo) with a one-ste…
- T-2847 [FEATURE M, done, 3 steps] Hook, guard, drive and Next-line messages print sampo spellings (sampo focus, sampo ask… — lesson: a scripted respell splits producers …
- decision 2026-10-31: [cites: user steer 2026-10-31: run the remaining independent missions in parallel lanes] Parallel Missions 5-8 (user steer 2026-10-31): fm lane refu…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_core.py, plugin/tests/test_lane_land.py, plugin/tests/test_lane_train.py, plugin/tests/test_macros.py, plugin/tests/test_verify_alias.py, …
## Close fields
CHANGELOG: A planned parent whose parts all closed is now named by sampo next (parent ready: its parts are done) and handed to the land's close pass, which closes it on verified criteria or lists it for a hand close with the reason (T-3954)
TITLE: Name and land-close a parent whose parts all closed (T-3954)
LESSON: A task that waits on others needs an owner for the moment its parts finish; when the main thread is kept free for the land, the land must be the one that notices
NUMBERS: none: no metric moves
DOCS: none: internal next and land behaviour, no user-facing doc names it
## Why not caught
nothing owned the moment a parent's parts all closed: no test asked next or the land for a parent whose parts were done; test_split and test_lane_land now do
## Preflight
Changed in scope since this was planned (2026-11-08): plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, plugin/tests/test_lane_train.py; re-ground the plan against them before editing
## Measurements
none: no metric moves
## Lessons
- A task that waits on others needs an owner for the moment its parts finish; when the main thread is kept free for the land, the land must be the one that notices
## Files touched
- docs/map/files-lib-3.md
- plugin/lib/sampo/core.py
- plugin/lib/sampo/train.py
- plugin/tests/test_lane_land.py
- plugin/tests/test_split.py
