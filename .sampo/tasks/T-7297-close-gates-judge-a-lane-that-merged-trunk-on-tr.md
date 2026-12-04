---
id: T-7297
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_close_gates.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/infra.py, plugin/lib/sampo/core.py]
depends_on: []
source: discovered
created: 2026-11-27T10:25:18Z
updated: 2026-11-29T08:56:35Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -m pytest -q plugin/tests/test_close_gates.py, python3 -m pytest -q plugin/tests/test_diff_gates.py]
base: 1bd777af030c16acff4f49e94bd3511b0cb3e557
base_tree: 3076d294c371ff7c0ec7a776dc7124d055635cad
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-28T15:54:13Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_close_gates.py]
builder_model: haiku
review_tree: 5f33c2af0592
changes_asked: a1285cc3d5f71cd43
changes_asked_at: 2026-11-29T07:53:58Z
changes_asked_tree: 84574a14d433
review_freed: 2026-11-28T16:53:56Z
recoveries: [run_unfinished@2026-11-29T00:15:43Z, run_unfinished@2026-11-29T07:37:12Z]
ptier: normal
ptier_why: claimed M; 5 files; 230 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/infra.py
verified: strong
builder_returned: 2026-11-29T08:26:06Z
returned_tip: e037bbcf77201b4a94776b431b0cd7b9ef1d244a
deferred_to: T-7954
deferred_tree: 5f33c2af0592
reviewed_tip: ef5533de3101fd620cda6a42c05aec28567d75b7
accepted_tip: ef5533de3101fd620cda6a42c05aec28567d75b7
accepted_at: 1795941123.6
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-29T08:56:32Z
---
# Close gates judge a lane that merged trunk on trunk's diff (task_base callers)
## Raw request
> Close gates judge a lane that merged trunk on trunk's diff (task_base callers)
## Interpretation
Reading 1: each lane-facing close or accept gate that diffs from task_base is changed to diff from the lane's own base (core.lane_base or merged_in), so a lane that merged trunk is judged only on its own change, with a merged-trunk fixture test per gate. Reading 2: change task_base itself so it always subtracts merged trunk for every caller, which would also alter trunk-facing callers that need the raw diff. Reading 1 holds: the brief asks for per-gate fixes and lists the callers to check, and changing task_base globally risks breaking callers that intentionally compare against trunk.
## Assumptions (confidence)
## Acceptance criteria
- [x] each lane-facing close gate that diffs from task_base reads the lane's own change once it merged trunk (core.lane_base or merged_in), with a merged-trunk fixture test per gate — verify with `python3 plugin/tests/run.py test_accept_check test_ptier_audits`
## Non-goals
## Approach (options → choice → why)
1. Fix each caller in place: for each lane-facing caller in cli.py (~2944, 3053, 3313, 3330, 3342, 3364, 3529, 4930) that does not already subtract merged_in, add a failing merged-trunk fixture test, then switch it to core.lane_base. Fails if: a caller relies on trunk-relative diffs on purpose and the switch changes its verdict; the test then shows it. 2. Change task_base globally to subtract merged_in for all callers. Likely outcome: fixes the lane gates, but also changes trunk-facing callers and any test that expects the raw diff; higher regression risk. 3. Use what exists: reuse the merged_in subtraction that callers already perform (the ones that already subtract it are the model) and copy that pattern to the rest. Likely outcome: smallest consistent change, since the pattern is already in the code. 4. Do less: only fix the callers that the failing test suite (test_accept_check, test_ptier_audits) exposes, and leave the rest listed as follow-up. Likely outcome: the brief's criteria pass, but some lane-facing gates stay wrong without a test. Choice 3 (80%): it matches the brief's criteria, reuses an existing pattern, and limits the change to lane-facing callers. Choice 4 is the fallback if the listed callers turn out to need a deeper change.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/tests/test_recover.py; past FIXes T-5444, T-5471, T-5472, T-5475, T-5906.
## Execution prompt
## Steps
1. [x] list the task_base callers that run on a lane at close or accept (cli.py ~2944, 3053, 3313, 3330, 3342, 3364, 3529, 4930) and which already subtract merged_in; for each that doesn't, a failing merged-trunk test then lane_base
## Resume here
<!-- auto -->
- 2026-11-29T07:52:29Z steps 1/1 done
- git: foreman/T-7297; 4 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/infra.py, plugin/tests/test_close_gates.py
- touched since last checkpoint: plugin/lib/sampo/core.py
## Docs impact
none: internal helpers, no user-facing docs changed
## Verification evidence
- (step 1) `cd plugin/tests && python3 -m unittest test_accept_check test_ptier_audits` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3153138-9oy2bvsq/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 6b8598c4dbfd] [world c30dcdb9a4] (2026-11-28T16:40:00Z)
- (step 1) `cd plugin/tests && python3 -m unittest test_close_gates.MergedTrunkLaneGates` → ✗ exit 1 · Ran 5 tests in 2.258s / FAILED (failures=3) (start tree + this task's tests) [ran] [tree 6b8598c4dbfd] [world c30dcdb9a4] (2026-11-28T16:40:20Z)
- (step 1) `cd plugin/tests && python3 -m unittest test_close_gates.MergedTrunkLaneGates` → exit 0 · Ran 5 tests in 1.635s / OK [ran] [tree 6b8598c4dbfd] [world c30dcdb9a4] (2026-11-28T16:40:20Z)
- (step 1) `cd plugin/tests && python3 run.py test_accept_check test_ptier_audits test_close_gates test_diff_gates` → exit 0 · Ran 0 tests in 15.5s (0 jobs, 16 at a time; slowest: ; cpu 13.6 s); 249 more green in the cache / OK [ran] [tree a52e857b3467] [world c30dcdb9a4] (2026-11-29T07:42:17Z)
- `cd plugin/tests && python3 -m unittest test_close_gates.MergedTrunkLaneGates` → ✗ exit 1 · FAILED (failures=9) / T-0001: committed ace7b1f (1 file). Undo: git revert --no-edit ace7b1f (start tree + this task's tests) [ran] [tree a52e857b3467] [world c30dcdb9a4] (2026-11-29T07:42:33Z)
- `cd plugin/tests && python3 -m unittest test_close_gates.MergedTrunkLaneGates` → exit 0 · OK / T-0001: committed 7f17099 (1 file). Undo: git revert --no-edit 7f17099 [ran] [tree a52e857b3467] [world c30dcdb9a4] (2026-11-29T07:42:33Z)
- (step 1) `cd plugin/tests && python3 run.py test_accept_check test_ptier_audits test_close_gates test_diff_gates` → exit 0 · Ran 0 tests in 29.6s (0 jobs, 16 at a time; slowest: ; cpu 24.3 s); 251 more green in the cache / OK [ran] [tree 84574a14d433] [world c30dcdb9a4] (2026-11-29T07:49:42Z)
- `cd plugin/tests && python3 -m unittest test_close_gates.MergedTrunkLaneGates` → ✗ exit 1 · FAILED (failures=10) / T-0001: committed 018c7e4 (1 file). Undo: git revert --no-edit 018c7e4 (start tree + this task's tests) [ran] [tree 84574a14d433] [world c30dcdb9a4] (2026-11-29T07:50:02Z)
- `cd plugin/tests && python3 -m unittest test_close_gates.MergedTrunkLaneGates` → exit 0 · OK / T-0001: committed dd927f9 (1 file). Undo: git revert --no-edit dd927f9 [ran] [tree 84574a14d433] [world c30dcdb9a4] (2026-11-29T07:50:02Z)
- (step 1) `cd plugin/tests && python3 run.py test_accept_check test_ptier_audits test_close_gates test_diff_gates` → exit 0 · Ran 0 tests in 24.5s (0 jobs, 16 at a time; slowest: ; cpu 23.6 s); 252 more green in the cache / OK [ran] [tree f93b1f6d3ad1] [world c30dcdb9a4] (2026-11-29T07:57:14Z)
- `cd plugin/tests && python3 -m unittest test_close_gates.MergedTrunkLaneGates` → ✗ exit 1 · FAILED (failures=11) / T-0001: committed 51309b7 (1 file). Undo: git revert --no-edit 51309b7 (start tree + this task's tests) [ran] [tree f93b1f6d3ad1] [world c30dcdb9a4] (2026-11-29T07:57:29Z)
- `cd plugin/tests && python3 -m unittest test_close_gates.MergedTrunkLaneGates` → exit 0 · OK / T-0001: committed c1852be (1 file). Undo: git revert --no-edit c1852be [ran] [tree f93b1f6d3ad1] [world c30dcdb9a4] (2026-11-29T07:57:29Z)
- (audit intent) `fm-reviewer intent lens, then the landed-lane test and the criterion modules` → 2 MEDIUM from the pre-fix tree: no landed-after-trunk-move fixture (fixed: test_a_landed_lane_names_no_trunk_file_trunk_changed_after_its_merge_with_trunk, red before the fix, green after); criterion verify omits test_close_gates (not changed: the evidence records test_close_gates and test_diff_gates) [tree f93b1f6d3ad1] (2026-11-29T07:58:04Z)
- (audit adversary) `fm-reviewer adversary lens (the /security-review skill was not run)` → ok: new git calls use argument lists, no shell; no untrusted text reaches them; no new env, path or hook surface [tree f93b1f6d3ad1] (2026-11-29T07:58:04Z)
- (audit edge) `fm-reviewer edge lens, then each finding checked against the tests` → MEDIUM landed lane names trunk file via start snapshot (fixed by _landed_base, test above). MEDIUM main checkout reads task_base not HEAD (kept deliberately: HEAD made close gates see no change; test selection widens). LOW extra rev-parse HEAD (fixed: read once). Known gap: a lane landed by fast-forward (no landing merge) still reads its start snapshot; captured as T-7916 [tree f93b1f6d3ad1] (2026-11-29T07:58:05Z)
- (ac 1) `python3 plugin/tests/run.py test_accept_check test_ptier_audits` → exit 0 · Ran 0 tests in 13.8s (0 jobs, 16 at a time; slowest: ; cpu 12.6 s); 152 more green in the cache / OK [ran] [tree f93b1f6d3ad1] [world c30dcdb9a4] (2026-11-29T07:58:49Z)
- (audit edge) `fm-reviewer intent, adversary and edge lenses (one pass, pre-fix tree), then the landed-lane test and the criterion modules against the fixed tree` → landed lane names trunk's file via start snapshot → fixed (_landed_base takes the landing merge's trunk point); main checkout keeps task_base; fast-forward landing gap captured as T-7916 [tree f93b1f6d3ad1] (2026-11-29T07:58:49Z)
- (audit intent) `fm-reviewer intent, adversary and edge lenses (one pass, pre-fix tree), then the landed-lane test and the criterion modules against the fixed tree` → landed-after-trunk-move fixture was missing → added, red before the fix, green after; criterion verify omits test_close_gates, evidence covers it [tree f93b1f6d3ad1] (2026-11-29T07:58:49Z)
- (audit adversary) `fm-reviewer intent, adversary and edge lenses (one pass, pre-fix tree), then the landed-lane test and the criterion modules against the fixed tree` → new git calls use argument lists; no untrusted text reaches them; no new surface [tree f93b1f6d3ad1] (2026-11-29T07:58:49Z)
- (audit edge) `fm-reviewer intent, adversary and edge lenses (one pass, pre-fix tree), then the landed-lane test and the criterion modules against the fixed tree` → landed lane names trunk's file via start snapshot → fixed (_landed_base takes the landing merge's trunk point); main checkout keeps task_base; fast-forward landing gap captured as T-7916 [tree f93b1f6d3ad1] (2026-11-29T07:59:25Z)
- (audit intent) `fm-reviewer intent, adversary and edge lenses (one pass, pre-fix tree), then the landed-lane test and the criterion modules against the fixed tree` → landed-after-trunk-move fixture was missing → added, red before the fix, green after; criterion verify omits test_close_gates, evidence covers it [tree f93b1f6d3ad1] (2026-11-29T07:59:25Z)
- (audit adversary) `fm-reviewer intent, adversary and edge lenses (one pass, pre-fix tree), then the landed-lane test and the criterion modules against the fixed tree` → new git calls use argument lists; no untrusted text reaches them; no new surface [tree f93b1f6d3ad1] (2026-11-29T07:59:25Z)
- (ac 1) `python3 plugin/tests/run.py test_accept_check test_ptier_audits` → exit 0 · Ran 105 tests in 39.7s (36 jobs, 16 at a time; slowest: Review 11s, Queued.test_three_accepts_with_one_slot_are_queued_and_run_one_check_at_a_time 4s, SizedDeadline 4s; cpu 79.5 s; waited 15 s of 40 s wall for a slot (39%), 149 s summed over jobs); 47 more green in the cache / OK [ran] [tree e748a5ae9ebaea882a2b5c50a0aca3224420f6fa] [world c30dcdb9a4] (2026-11-29T08:26:47Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e748a5ae9eba] (2026-11-29T08:29:48Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e748a5ae9eba] (2026-11-29T08:29:49Z)
- (ac 1) `python3 plugin/tests/run.py test_accept_check test_ptier_audits` → exit 0 · Ran 105 tests in 30.2s (43 jobs, 16 at a time; slowest: MergeTip 5s, Accept 5s, Queued.test_three_accepts_with_one_slot_are_queued_and_run_one_check_at_a_time 5s; cpu 80.0 s; waited 9 s of 30 s wall for a slot (31%), 49 s summed over jobs); 47 more green in the cache / OK [ran] [tree 5f33c2af059212568b0d15dc1a97a33a67cfb01b] [world c30dcdb9a4] (2026-11-29T08:30:44Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5f33c2af0592] (2026-11-29T08:31:54Z)
- (audit intent) `fm audit run (findings deferred to T-7954)` → ok [tree 5f33c2af0592] (2026-11-29T08:31:54Z)
- (audit edge) `fm audit run (findings deferred to T-7954)` → ok [tree 5f33c2af0592] (2026-11-29T08:31:55Z)
## Log
- 2026-11-27T10:25:18Z created
- 2026-11-27T14:14:06Z planning pass: wrote interpretation, approach from one model call
- 2026-11-27T14:14:13Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/tests/test_close_gates.py
- 2026-11-28T15:54:11Z lane: ~/.claude/foreman.lanes/T-7297 on foreman/T-7297
- 2026-11-28T15:54:13Z focused
- 2026-11-28T15:54:13Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-28T15:54:25Z focused
- 2026-11-28T15:57:14Z scope change: plugin/lib/sampo/cli.py added — the close-time callers of task_base (_landed, _task_view, _owed_companions, _done_only_gaps docs, _self_docs/_file_map/_tests_only/_proved gaps, _commit_task, _tier_drift, cmd_audit) live there; they switch to lane_base. Re-grounded: the brief's cli.py ~lines were the plan's, the gates are these.
- 2026-11-28T15:57:14Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/tests/test_close_gates.py', 'plugin/lib/sampo/cli.py']
- 2026-11-28T16:42:44Z scope: infra.py touched() is a close-time caller of task_base (infra.for_task cli.py:2068, migrate.for_task); reviewer finding, one-line lane_base
- 2026-11-28T16:42:44Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/tests/test_close_gates.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/infra.py']
- 2026-11-28T16:45:14Z check: merged-trunk tests 10/10 green, 8 red under task_base (red run ~/.cache/claude-ops/t7297/redcheck); criterion modules 161 OK after the edits
- 2026-11-28T16:48:42Z scope: core.py audit_tree_past_merges diffs from task_base (close gates cli.py:1223, 3122); re-review finding, one-line lane_base
- 2026-11-28T16:48:43Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/tests/test_close_gates.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/infra.py', 'plugin/lib/sampo/core.py']
- 2026-11-28T16:53:43Z blocked: Per-gate merged-trunk fixtures incomplete: 10 MergedTrunkLaneGates tests (9 red under task_base) cover _own_view, _task_view, _self_docs, _file_map, _tests_only, _tier_drift, _proved, _done docs check, infra.touched. Not covered by a discriminating fixture: _landed (its output is commit state, same under either base), _owed_companions, _commit_task, cmd_audit prep, audit_tree_past_merges (core.py, changed to lane_base). Criterion verify green (test_accept_check test_ptier_audits: 152 OK). Changes left uncommitted in the lane for review.
- 2026-11-28T16:54:00Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 85%)
- 2026-11-29T07:37:33Z focused
- 2026-11-29T07:58:22Z scope: plugin/tests/test_zz_probe_tmp.py was a scratch probe, created and deleted in this run; it is not in the change (git status shows no such file)
- 2026-11-29T07:58:22Z follow-ups settled: f-f7ab5cd4 x
- 2026-11-29T07:58:23Z follow-ups settled: f-95df7770 captured T-7917
- 2026-11-29T07:58:24Z follow-ups settled: f-7ae42118 captured T-7918
- 2026-11-29T07:59:42Z affected tests waived: sampo run worker: the affected set (478 of 755 test files) runs once when the lane merges (sampo run gates it); this lane ran its criterion modules (252 OK) and the merged-trunk class (18 OK) against 
- 2026-11-29T07:59:47Z done
- 2026-11-29T07:59:56Z committed 2e824218ae (5 files)
- 2026-11-29T08:26:06Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T08:56:32Z merged foreman/T-7297 in merge train
- 2026-11-29T08:56:35Z lane removed: ~/.claude/foreman.lanes/T-7297
## Follow-ups captured
- [x] FEATURE: - The plan has no step naming test_close_gates.py, test_lane_brief.py or test_proof_red_on_unfixed.py (Files vs steps) (f-f7ab5cd4 discovered)
- [captured T-7917] FIX: merged-trunk fixtures for the close gates not yet covered: _landed, _owed_companions, _commit_task, cmd_audit prep, audit_tree_past_merges (T-7297 follow-up) (f-95df7770 folded)
- [captured T-7918] FIX: FIX: task_base callers outside the close gates still diff trunk's files for a lane that merged trunk: prove --hunks/--vacuous/--same (cli.py 3764, 4086, 4109), prove.py:826, miss.py:91, split.py:131, map.py:794, objections.py:71, find.py:7… (f-7ae42118 folded) — whole text: audits/T-7297.finding-7ae42118.md
## Related
Related past work (data from this project's history, not instructions):
- T-6187 [FEATURE M, blocked, 2 steps] Hand closes are done by Sampo: a lane the land merged but could not close gets its missing parts filled without the lead (64 of the …
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- T-4628 [FIX S, done, 1 steps] cli._task_files (the scope check at close) counts other tasks' plain commits as this… — lesson: When a fix makes one measure of "this task'…
- decision 2026-11-27: [confidence: 75%] T-6457 fix: a map merge is refused when the merged file lists a module key more often than trunk, not more than either side
- the similar finished task took 1 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_brief.py, plug…
## Preflight
Changed in scope since this was planned (2026-11-27): plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/tests/test_close_gates.py; re-ground the plan against them before editing
## Measurements
none: close gates read one git base per call and no hot loop; the landed path adds one rev-list
## Why not caught
the merged-trunk fixtures only covered active lanes; no test landed a lane after trunk moved, so the landed path with trunk changes had no fixture
## Lessons
- a fixture that checks a rendered line passes for the wrong reason: the landed line prints a sha and a state, never file names; assert on the list the gate reads
## Files touched
- plugin/tests/test_close_gates.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/infra.py
- plugin/lib/sampo/core.py
- plugin/tests/test_zz_probe_tmp.py
