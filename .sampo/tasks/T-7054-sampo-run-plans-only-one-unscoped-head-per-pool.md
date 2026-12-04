---
id: T-7054
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-27T01:21:47Z
updated: 2026-11-27T04:10:00Z
asked: derived
builder_model: haiku
base: 231040301a5fd6e1ce95175f0901b10742050a8b
base_tree: 746b533cba6a62046dc90cc6597905a6a54cc425
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-27T03:43:14Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
review_tree: dafb914e0a8d
changes_asked: ade3405eb825fb23a
changes_asked_at: 2026-11-27T03:56:40Z
changes_asked_tree: 75898b1e4a25
ptier: normal
ptier_why: claimed M; 291 changed lines
verified: strong
builder_returned: 2026-11-27T04:00:45Z
reviewed_tip: 62446bdb6218bb055767bbd35fe3b34d982bdf5c
accepted_tip: 62446bdb6218bb055767bbd35fe3b34d982bdf5c
accepted_at: 1795752195.5
pilot_outcome: accepted
lane_stop: merged 2026-11-27T04:09:58Z
---
# Sampo run plans only one unscoped head per pool pass (plan_head, one Haiku call), so…
## Raw request
> sampo run plans only one unscoped head per pool pass (plan_head, one Haiku call), so with 255 planned tasks lacking a scope a 16-wide pool fills about one slot a minute and idles; plan up to the free-slot count of heads per pass, in parallel, with the same tracked-file check
## Interpretation
Reading 1: when the pool has k free slots and the queue head is unscoped, one pass scopes up to k planned tasks (cap 8) instead of one, so a 16-wide runner fills its slots in minutes instead of running 5 wide behind 255 unscoped tasks. Reading 2: scope the whole backlog in the background. Ruled out as the default: it spends on tasks that may never run and the scopes go stale.
## Assumptions (confidence)
## Acceptance criteria
- [x] with k free slots and k unscoped planned tasks, one pass scopes up to min(k, 8) of them with one model call and one git ls-files read — verify with `python3 plugin/tests/run.py test_serve -k PlanHeads`
- [x] a malformed entry in the model's reply skips only that task and the rest are written — verify with `python3 plugin/tests/run.py test_serve -k PlanHeadsPartial`
## Non-goals
## Approach (options → choice → why)
1) plan_heads(p, heads): one Haiku call for up to k heads sharing one git ls-files read (the file list is most of the prompt, so this is cheaper per task than k calls); a malformed entry skips only that task. Fails if: quality drops with many tasks per prompt (cap 8, fall back to one call per task on a parse failure). 2) k parallel plan_head calls. Fails if: k times the file-list tokens. 3) Background backlog planner. Fails if: stale scopes and spend on tasks never run. 4) Do nothing. Fails if: slots stay empty (5 of 16 on 2026-11-27). 5) Use what exists: plan_head already makes the Haiku call and writes scope and plan_verify; extend it to take a list and reuse its parser per entry. Fails if: its prompt cannot hold several briefs (then option 2). Choice 1 (80%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_parallel.py, CHANGELOG.md, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_run_slots.py; past FIXes T-6399, T-6409, T-6412, T-6444, T-6480.
## Execution prompt
## Steps
1. [x] Failing tests first: test_serve -k PlanHeads, PlanHeadsPartial
2. [x] serve: plan_heads over the next unscoped planned tasks, one call, per-entry parse and write
3. [x] pool loop: call it with room when the head is unscoped; the tally counts what it scoped
4. [x] docs: CHANGELOG
## Resume here
<!-- auto -->
- 2026-11-27T03:56:03Z steps 4/4 done
- git: foreman/T-7054; 3 uncommitted: CHANGELOG.md, plugin/lib/sampo/serve.py, plugin/tests/test_serve.py
## Docs impact
CHANGELOG.md: pool planning in one call, entry skips and fenced replies (T-7054)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_serve -k PlanHeads` → exit 0 · Ran 7 tests in 4.8s (7 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 2s, PlanHeads.test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run 2s, PlanHeads.test_PlanHeads_a_pool_pass_plans_the_head_then_the_next_unscoped_queued_tasks_up_to_its_free_slots 1s; cpu 9.5 s) / OK [ran] [tree 75898b1e4a25] [world c30dcdb9a4] (2026-11-27T03:52:31Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k PlanHeads` → exit 0 · Ran 7 tests in 7.2s (7 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 2s, PlanHeads.test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run 2s, PlanHeads.test_PlanHeads_a_pool_pass_plans_the_head_then_the_next_unscoped_queued_tasks_up_to_its_free_slots 1s; cpu 9.7 s; waited 5 s of 7 s wall for a slot (75%), 23 s summed over jobs) / OK [ran] [tree 75898b1e4a25] [world c30dcdb9a4] (2026-11-27T03:52:39Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k PlanHead` → exit 0 · Ran 7 tests in 7.3s (7 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 2s, PlanHeads.test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run 2s, PlanHeads.test_PlanHeads_a_pool_pass_plans_the_head_then_the_next_unscoped_queued_tasks_up_to_its_free_slots 1s; cpu 9.6 s; waited 6 s of 7 s wall for a slot (80%), 20 s summed over jobs) / OK [ran] [tree 75898b1e4a25] [world c30dcdb9a4] (2026-11-27T03:52:47Z)
- (step 4) `grep -c 'T-7054' CHANGELOG.md` → exit 0 · 1 [ran] [tree 75898b1e4a25] [world c30dcdb9a4] (2026-11-27T03:52:48Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k PlanHeadsPartial` → exit 0 · Ran 2 tests in 1.7s (2 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsPartial_a_malformed_entry_skips_only_its_task_and_the_rest_are_written 0s, PlanHeads.test_PlanHeadsPartial_a_failed_call_names_every_gap_and_writes_nothing 0s; cpu 1.6 s) / OK [ran] [tree 75898b1e4a25] [world c30dcdb9a4] (2026-11-27T03:52:50Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k PlanHeads` → exit 0 · Ran 8 tests in 4.2s (8 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 2s, PlanHeads.test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run 2s, PlanHeads.test_PlanHeads_a_pool_pass_plans_the_head_then_the_next_unscoped_queued_tasks_up_to_its_free_slots 1s; cpu 10.0 s) / OK [ran] [tree a449055d13b4] [world c30dcdb9a4] (2026-11-27T03:58:01Z)
- (audit intent) `fm-reviewer pass` → changes needed on the pre-fix diff: fenced reply lost every task in its call (FIXED: _plan_doc reads the first object, test PlanHeadsPartial_a_reply_wrapped_in_a_fence_or_prose); non-serve skip of an unscoped head undocumented (FIXED: _run_pool docstring, CHANGELOG, decision); planned-but-blocked head leaves free slots unplanned (CAPTURED T-7114); criteria 1-2 met by test_serve -k PlanHeads and -k PlanHeadsPartial [tree a449055d13b4] (2026-11-27T03:59:27Z)
- (audit adversary) `fm-reviewer pass` → LOW, accepted: each task title is in one planning prompt, so one title can steer another task's scope; bounded: scope takes only tracked files (known set, at most 6) and plan_verify is stored but nothing executes it; no new exec or deserialization beyond the existing json.loads [tree a449055d13b4] (2026-11-27T03:59:28Z)
- (audit edge) `fm-reviewer pass` → ok after the fenced-reply fix: an empty, failed or timed-out call names each gap and writes nothing (test_PlanHeadsPartial_a_failed_call); a missing ls-files read gives an empty tracked list so every gap is no scope; non-ASCII paths quoted by ls-files without -z (pre-existing, CAPTURED T-7115) [tree a449055d13b4] (2026-11-27T03:59:28Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k PlanHeads` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T03:58:01Z [ran] [tree a449055d13b4] [world c30dcdb9a4] (2026-11-27T03:59:47Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k PlanHeadsPartial` → exit 0 · Ran 3 tests in 1.9s (1 jobs, 16 at a time; slowest: PlanHeads 1s; cpu 1.6 s) / OK [ran] [tree a449055d13b4] [world c30dcdb9a4] (2026-11-27T03:59:47Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge) on the diff; fenced-reply and docs findings fixed test-first; test_serve, test_run_slots, test_parallel, test_run green (626 tests, FOREMAN_NO_TEST_CACHE=1)` → an empty, failed or fenced reply names or scopes each task; no partial writes on failure [tree a449055d13b4] (2026-11-27T03:59:47Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge) on the diff; fenced-reply and docs findings fixed test-first; test_serve, test_run_slots, test_parallel, test_run green (626 tests, FOREMAN_NO_TEST_CACHE=1)` → an empty, failed or fenced reply names or scopes each task; no partial writes on failure [tree a449055d13b4] (2026-11-27T04:00:06Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a449055d13b4] (2026-11-27T04:01:45Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a449055d13b4] (2026-11-27T04:01:45Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree dafb914e0a8d] (2026-11-27T04:03:10Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree dafb914e0a8d] (2026-11-27T04:03:11Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree dafb914e0a8d] (2026-11-27T04:03:11Z)
## Log
- 2026-11-27T01:21:47Z created
- 2026-11-27T01:25:34Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py']
- 2026-11-27T03:43:06Z lane: ~/.claude/foreman.lanes/T-7054 on foreman/T-7054
- 2026-11-27T03:43:14Z focused
- 2026-11-27T03:43:14Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-27T03:43:22Z focused
- 2026-11-27T03:51:34Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py', 'CHANGELOG.md']
- 2026-11-27T03:51:35Z scope widened to CHANGELOG.md: the step 4 docs entry the brief names (the changelog line for the batched planning pass)
- 2026-11-27T04:00:11Z affected tests waived: the affected set is 81 of 731 files (34%): too big for a close; every module this diff touches (test_serve, test_run_slots, test_parallel, test_run; 626 tests) ran green in this lane, and the lane's m
- 2026-11-27T04:00:14Z done
- 2026-11-27T04:00:23Z committed adb264a73 (3 files)
- 2026-11-27T04:00:45Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T04:09:58Z merged foreman/T-7054 in merge train
- 2026-11-27T04:10:00Z lane removed: ~/.claude/foreman.lanes/T-7054
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6551 [FEATURE M, done, 2 steps] The runner derives a scope for a planned S/M task that has none, from the repo files its brief names, so 110 scopeless tasks and the ~2…
- T-7053 [FEATURE M, done, 4 steps] Sampo run picks an M task whose brief lacks Interpretation or a use-what-exists Approach… — lesson: A pool gate needs the same predicat…
- T-6412 [FIX M, done, 1 steps] Sampo run --parallel 6 beside serve started only 1 lane (T-5501) while more S/M scoped…
- decision 2026-11-25: fm run derives a scope for every queued scopeless planned S/M task (not only the head), once per run, before each pick, in the pool and in the main …
- similar finished tasks took 1–4 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_serve.py
## Preflight
Changed in scope since this was planned (2026-11-27): plugin/lib/sampo/serve.py, plugin/tests/test_serve.py; re-ground the plan against them before editing
## Lessons
- A batched model reply needs per-entry parsing and a tolerant object read, or one fence costs every task in the call
## Files touched
- plugin/tests/test_serve.py
- plugin/lib/sampo/serve.py
- CHANGELOG.md
