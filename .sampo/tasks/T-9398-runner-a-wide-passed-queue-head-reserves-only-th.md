---
id: T-9398
type: FIX
tier: M
status: planned
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py, plugin/tests/test_parallel.py]
depends_on: []
source: discovered
created: 2026-12-01T10:55:11Z
updated: 2026-12-03T05:40:45Z
asked: derived
inferred_deps: [T-8408]
inferred_why: T-8408: named in its request
lane_branch: foreman/T-9398
base: 4ced5e57a0d0582115b6685f6a2b469c30f8ba0f
base_tree: 3487c7d70595d7c6f28f646337b59f4139863574
lane_born: 2026-12-02T08:45:04Z
predict_minutes: 48
predict_attempts: 1
plan0_at: 2026-12-02T08:45:08Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
builder_model: haiku
run_kept: ~/.claude/foreman.lanes/T-9398
resume_model: sonnet
builder: 2026-12-03T05:40:45Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Runner: a wide passed queue head reserves only the files it is blocked on, not its whole scope (62 tasks wait behind T-8408's 14-file scope for lanepilot.py alone, 14 slots idle); _file_blocked in _run_pool too
## Raw request
> Runner: a wide passed queue head reserves only the files it is blocked on, not its whole scope (62 tasks wait behind T-8408's 14-file scope for lanepilot.py alone, 14 slots idle); _file_blocked in _run_pool too
## Interpretation
Reading 1 (taken): _batch (serve.py:883) reserves a passed wide queue head's whole scope: its held set is built from the passed tasks' full scopes (T-8108 line, serve.py ~915). A head behind a live lane therefore holds all 14 files of T-8408's scope for lanepilot.py alone, so 62 tasks wait and 14 slots idle. The head should reserve only the files it is blocked on (those a live running lane holds, as _head_hold's file test finds them), its full scope only once those clear, and the fill starts every task that touches none of the reserved files. _file_blocked (serve.py:1020, used by _run_pool at serve.py:2589) applies the same rule. Reading 2 (ruled out): drop the head's reservation altogether: ruled out because later tasks would then overtake the head on its own files, the starvation T-7190 and T-7702 exist to prevent.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a passed head whose scope overlaps a live running lane on one file lets a ready task that shares only the head's other files start, while a task touching the blocked file still waits — verify with `python3 plugin/tests/run.py test_serve -k HeadHold`
- [ ] _file_blocked (serve.py, used by _run_pool) applies the same rule and skips stuck lanes like T-9372's _head_hold — verify with `python3 plugin/tests/run.py test_serve -k FileBlocked`
## Non-goals
## Approach (options → choice → why)
1) Reserve the blocked files only, the full scope once they clear (chosen): _head_hold returns the blocked file set; _batch holds that set for a passed head; _file_blocked applies the same set. Likely outcome: tasks on the head's other files start at once and the 62-task wait falls. Fails if: the blocked set is too narrow, so a later task on a blocked file starts before the head; the test on the blocked file guards this. 2) Split the wide head by scope: use what exists (sampo batch or a lead split of T-8408). Likely outcome: no runner change, but the runner stays wrong for the next wide head. Fails if: the head cannot be split by file, as with a single large module. 3) Do less: wait for T-9372, which frees heads only behind stuck lanes. Likely outcome: no change for a head behind a live lane, the case here. Fails if: the 14 idle slots stay idle, which is the bug. Choice 1 (80%): it fixes the runner at its cause, reuses the file test of _head_hold, and keeps the T-7190 and T-7702 no-starvation rule; the 20% is a blocked set that misses a file, which the HeadHold test on the blocked file catches.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, CHANGELOG.md, plugin/tests/test_parallel.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py; past FIXes T-6399, T-6409, T-6412, T-6444, T-6480.
## Execution prompt
## Steps
1. [x] Red first: test_serve classes HeadHold (a passed head on one live-lane file: a task on its other files starts, one on the blocked file waits) and FileBlocked (_file_blocked applies the same rule and skips a stuck lane); run each with -k and keep them red; sampo task prove
2. [x] serve.py: _batch's held set for a passed head (T-8108, ~line 915) and _file_blocked (1020) reserve the head's blocked files only, its full scope once those clear; -k HeadHold and -k FileBlocked green
## Resume here
<!-- auto -->
- 2026-12-02T09:32:51Z step 1/2: Red first: test_serve classes HeadHold (a passed head on one live-lane file: a task on its other files starts, one on the blocked file waits) and FileBlocked (_file_blocked applies the same rule and skips a stuck lane); run each with -k and keep them red; sampo task prove
- git: foreman/T-9398; 2 uncommitted: plugin/lib/sampo/serve.py, plugin/tests/test_serve.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_serve -k HeadHold` → ✗ exit 1 · run.py: no test matches test_serve with -k HeadHold; did you mean -k test_ResumeCauseChanges_an_accept_at_the_head_holds_the_lane_for_the_land? [ran] [world c30dcdb9a4] (2026-12-02T08:45:02Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k FileBlocked` → ✗ exit 1 · run.py: no test matches test_serve with -k FileBlocked [ran] [world c30dcdb9a4] (2026-12-02T08:45:02Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_serve -k HeadHold 2>&1 | tail -40` → ✗ exit 1 · Ran 3 tests in 30.2s (1 jobs, 14 at a time; slowest: HeadHold 3s; cpu 7.6 s; waited 16 s of 30 s wall for a slot (52%), 16 s summed over jobs) / FAILED (1 classes: test_serve.HeadHold) [ran] [tree 5b43ee04e4a7] [world c30dcdb9a4] (2026-12-02T08:47:40Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_serve -k HeadHold 2>&1 | grep -v "^$" | head -60` → ✗ exit 1 · Ran 3 tests in 8.9s (1 jobs, 14 at a time; slowest: HeadHold 3s; cpu 2.9 s) / FAILED (1 classes: test_serve.HeadHold) [ran] [tree 95865cd22020] [world c30dcdb9a4] (2026-12-02T08:58:11Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k HeadHold -k FileBlocked` → exit 0 · Ran 3 tests in 6.3s (1 jobs, 14 at a time; slowest: HeadHold 3s; cpu 3.1 s) / OK [ran] [tree 97340a4c1132] [world c30dcdb9a4] (2026-12-02T10:06:43Z)
- (step 2) `python3 plugin/tests/run.py test_serve test_parallel -k HeadHold -k FileBlocked -k UnlandedShare -k HoldCascade -k HeadYields -k HeadStuckLane -k FreeFill -k test_a_head_blocked` → exit 0 · Ran 32 tests in 258.2s (26 jobs, 14 at a time; slowest: UnlandedShare.test_a_300_kb_file_is_still_shared_by_16_lanes 7s, UnlandedShare.test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits 6s, Parallel.test_FreeFill_with_the_yields_spent_the_free_slots_still_fill_past_the_head 5s; cpu 40.4 s; waited 255 s of 258 s wall for a slot (99%), 2143 s summed over jobs; left free slots to others: a priority run 2 s of 258 s wall) / OK [ran] [tree 97340a4c1132] [world c30dcdb9a4] (2026-12-02T10:11:10Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k HeadHold` → ✗ exit 1 · run.py: no test matches test_serve with -k HeadHold; did you mean -k test_ResumeCauseChanges_an_accept_at_the_head_holds_the_lane_for_the_land? [ran] [world c30dcdb9a4] (2026-12-03T05:39:50Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k FileBlocked` → ✗ exit 1 · run.py: no test matches test_serve with -k FileBlocked [ran] [world c30dcdb9a4] (2026-12-03T05:39:50Z)
## Log
- 2026-12-01T10:55:11Z created
- 2026-12-01T10:55:20Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py'], priority=urgent
- 2026-12-01T10:55:21Z after T-9372 (same serve.py functions _batch/_head_hold); T-9372 frees heads only behind stuck lanes, so a head behind a live lane still holds its whole scope
- 2026-12-02T08:45:04Z lane: ~/.claude/foreman.lanes/T-9398 on foreman/T-9398
- 2026-12-02T08:45:08Z focused
- 2026-12-02T08:45:08Z predicted from its closes: 48 min, 1 attempt(s)
- 2026-12-02T08:45:29Z focused
- 2026-12-02T08:45:40Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9398.builder.md
- 2026-12-02T09:56:27Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_parallel.py']
- 2026-12-02T09:56:30Z scope widened to test_parallel.py: its one head-hold expectation (test_a_head_blocked_by_a_running_lane_doesnt_starve_behind_a_later_task) encodes the old whole-scope hold that this task replaces
- 2026-12-02T10:06:35Z step 1 red, observed before the fix: HEAD serve.py fails HeadHold (0 != ['T-0003']) and FileBlocked stuck-lane (True is not False); FileBlocked live-lane passes on HEAD as its guard
- 2026-12-03T04:43:57Z blocked: T-9398 stopped a third time (stalled 15+ min) after 2 recoveries: attempt 1 at 2026-12-02T09:34:03Z (?); attempt 2 at 2026-12-02T17:15:44Z (?)
- 2026-12-03T05:33:33Z lane removed: ~/.claude/foreman.lanes/T-9398 (branch foreman/T-9398 kept: not merged)
- 2026-12-03T05:34:46Z unblocked
- 2026-12-03T05:40:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9398.builder.md
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-9177 [FIX M, active, 3 steps] Runner plan fill leaves heads gapped: missing reply entries never re-asked, a once-started planned task never filled, the idle tally hide…
- T-8403 [FIX M, active, 8 steps] Batch: Repeated failure: another land running; A parked pipeline fix (it changes the p…; Sampo lane recover leaves meta… — lesson: a lock…
- T-8407 [FIX M, done, 5 steps] Batch: Review findings left on T-7047 after it…; Review findings left on T-7279 after it…; A lane stacked on a blocked … — lesson: a reset …
- decision 2026-12-01: [confidence: 80%] [revisit: after 2026-12-15] T-9304: a queued task whose own merge is on trunk stays active for a hand close when its lane is remov…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_batch_T6632.py, plugin/tests/test_serve.py
## Preflight
Changed in scope since this was planned (2026-12-01): plugin/lib/sampo/serve.py, plugin/tests/test_serve.py; re-ground the plan against them before editing
