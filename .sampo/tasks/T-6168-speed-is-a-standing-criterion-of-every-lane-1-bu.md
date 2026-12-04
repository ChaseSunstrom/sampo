---
id: T-6168
type: FEATURE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-23T04:23:23Z
updated: 2026-11-26T19:52:00Z
asked: verbatim
builder_model: haiku
base: ea0fe13dc17e1e5241052420f08ec6a9c133e392
base_tree: 332708ba99c93744da98af7d2a08432b6eab8267
predict_minutes: 39
predict_attempts: 1
plan0_at: 2026-11-23T04:25:48Z
plan0_scope: []
base_note: Calibration: this plan states Choice 75% where FEATURE M closes (860) held on the first finish 96% of the time: 21 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
pilot_for: 2026-11-26T03:44:49Z
builder_returned: 2026-11-26T03:44:49Z
review_tree: ad71ed0f3ed9
pilot_tip: 4e6a3360e3f162ab11b88be6cda29bce94296054
pilot_ok: []
changes_asked: lane-pilot
changes_asked_at: 2026-11-25T21:56:21Z
changes_asked_tree: cfe6153ecb7b
inferred_deps: [T-6161]
inferred_why: T-6161: named in its request
pilot_code: 39d00cbaae73
pilot_done_for: 2026-11-26T03:44:49Z
pilot_done_tip: d5c4b392cfd866f97e80b80ce8d6910ae386eeb5
pilot_outcome: accepted
deferred_to: T-6890
deferred_tree: ad71ed0f3ed9
reviewed_tip: d5c4b392cfd866f97e80b80ce8d6910ae386eeb5
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/lib/sampo/session.py, plugin/lib/sampo/setup.py, 5 left out; hook, guard, schema or migration path: mods/sampo-ui/hooks/register.tsx, plugin/lib/fmguard.py, plugin/tests/test_guard.py, 3 left out
accepted_tip: d5c4b392cfd866f97e80b80ce8d6910ae386eeb5
accepted_at: 1795664845.5
resolves: [merge_conflict@2026-11-26T03:34:23Z]
lane_stop: merged 2026-11-26T03:51:55Z
verified: strong
unproven: [docs]
---
# Speed is a standing criterion of every lane. (1) builder_brief names the hot path the…
## Raw request
> FEATURE!: Speed is a standing criterion of every lane. (1) builder_brief names the hot path the task touches (hooks, guard, CLI verbs, lane/train/land, run.py), asks for its time before and after on the NUMBERS line, and says that work which can run off the critical path (in the background, cached per tree, bounded by a wall cap) must. (2) The review prep adds the performance lens to every lane whose diff touches a hot-path file, not only PERFORMANCE tasks, and a lane whose NUMBERS line is empty while it touches a hot path gets a finding. (3) The train records each picked class's wall time and each lane's stage times (brief to launch, precheck, gate, land) in its run record. A class whose wall time rises past 50% and 10 s over its median of the last 5 trains, or a stage past 2x its median, files a discovered task naming the lane that caused it. Cost stays first: a slowdown with a measured cost win and a stated bound passes with a note; a blatant slowdown is refused at accept (it blocks a builder start, puts a subprocess on a hook path, or runs the full suite every train).
> CONTEXT: the user, 2026-11-22: "all of the changes need to be fast, performant, etc. add that as part of the things to do, on top of the cost, I want cost to be prioritized so more stuff gets done, but don't just allow blatent slowdowns, etc. and even improving speed, etc." What is gated today: hook p95 at the ship (selfgate RISE 15%) and the hot CLI verbs' CPU ratio (speed_promises). Not gated: the latency of every other path a lane can touch, the train's per-class test wall time, and the lane stage times (brief to launch, precheck, train gate, land). Today's cost lanes all add work to those paths: red-on-base runs at brief time (T-6158), a precheck of up to 300 s (T-6103), a wider train test pick (T-6160), a parse per reviewer Bash call (T-6161), an outline parse per refused Read (T-6125).
> DONE-WHEN: a stub lane touching hooks.py gets the speed lines in its brief and the performance lens in its review prep, and an empty NUMBERS line is a finding; a stub train whose class wall time doubles files a discovered task naming the lane; stage times are in the run record :: python3 plugin/tests/run.py test_lanes -k SpeedStanding
## Interpretation
The user wants every change to be fast. Cost comes first, but a blatant slowdown is never allowed, and speed gains are wanted. Two things are gated today: hook p95 at the ship (selfgate RISE) and the hot CLI verbs' CPU (speed_promises). Nothing asks a lane what it does to the latency of the path it touches, and nothing watches the train's per-class test wall time or the lane stage times. Reading 1 (chosen): speed becomes a standing part of every lane's brief, review and train record. builder_brief names the hot path a task's scope touches and asks for its before and after time on NUMBERS. The review prep adds the performance lens to any lane whose diff touches a hot-path file, and an empty NUMBERS line there is a finding. The train records each picked class's wall time and each lane's stage times (brief to return, return to merge) in its run record. A class past 50% and 10 s over its median of the last 5 trains, or a stage past 2x its median, files a discovered task that names the lane. Reading 2: one more full benchmark run per train. Ruled out as the main path because it adds minutes to every train, which is the slowdown this task exists to stop.
## Assumptions (confidence)
## Acceptance criteria
- [x] speed follows every lane: a stub lane touching hooks.py gets the hot-path speed lines in its brief and the performance lens in its review prep, an empty NUMBERS line on it is a finding, and a lane touching only docs gets neither; a stub train whose picked class's wall time doubles past its 5-train median files one discovered task naming the lane, and each lane's stage times are in the run record — verify with `python3 plugin/tests/run.py test_lanes -k SpeedStanding`
- [x] cost stays first: a slowdown with a measured cost win and a stated bound passes accept with a note; a blatant slowdown (the change blocks a builder's start, adds a subprocess on a hook path, or makes every train run the full suite) is a blocking finding at accept — verify with `python3 plugin/tests/run.py test_lanes -k SpeedStandingAccept`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: builder_brief's text, the review prep's lens picker (the PERFORMANCE-task performance lens), fm-reviewer's performance item, the train's run record and the class times run.py already measures, the task log's 'builder brief' and 'merged … in merge train' timestamps, and sampo task new --source discovered. It fails if the flags are noisy on a loaded machine. The bar is relative to a 5-train median, needs both 50% and 10 s, and files at most one task per class per day. 2) A separate perf daemon that samples every stage. It fails because it adds a process and a second record. 3) Do less: the brief line only. It fails because nothing checks the line and slowdowns stay unseen. Choice 1 (75%).
## Risks and rollback
Risk: noisy flags on a loaded machine file junk tasks; the bar needs both +50% and +10 s over a 5-train median, at most one task per class per day. Risk: the brief grows; the speed lines appear only for hot-path scopes. Rollback: revert the commit; the run record's new fields are ignored by older readers.
## Execution prompt
## Steps
1. [x] test-first: SpeedStanding (brief lines, review lens, NUMBERS finding, class-time flag, stage times) red on trunk
2. [x] lanes.py builder_brief and the review prep's lens pick by hot-path files; train.py records class wall and stage times, compares with the 5-train median, files the discovered task (once per class per day)
3. [x] fm-reviewer.md performance item applies to hot-path diffs; docs/map line
## Resume here
<!-- auto -->
- 2026-11-23T04:45:35Z step 1/3: test-first: SpeedStanding (brief lines, review lens, NUMBERS finding, class-time flag, stage times) red on trunk
- git: worktree-agent-a48b4e590ed7b8cdb; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/lanes.py, .fm-scratch/time_lanes.py, plugin/tests/test_lanes.py, plugin/lib/sampo/train.py
## Docs impact
none: the speed lines live in the brief and the SpeedStanding tests; the note wording is `lanes.SPEED_NOTE`.
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k SpeedStanding` → ✗ exit 1 · Ran 9 tests in 8.8s (2 jobs, 16 at a time; slowest: SpeedStanding 0s, SpeedStandingAccept 0s; cpu 5.4 s) / FAILED (2 classes: test_lanes.SpeedStanding, test_lanes.SpeedStandingAccept) [ran] [tree 77d405233db8] [world c30dcdb9a4] (2026-11-23T04:28:32Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k SpeedStanding` → ✗ exit 1 · Ran 9 tests in 3.2s (2 jobs, 16 at a time; slowest: SpeedStanding 0s, SpeedStandingAccept 0s; cpu 1.6 s) / FAILED (2 classes: test_lanes.SpeedStanding, test_lanes.SpeedStandingAccept) [ran] [tree 77d405233db8] [world c30dcdb9a4] (2026-11-23T04:29:00Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k SpeedStanding` → exit 0 · Ran 9 tests in 1.6s (2 jobs, 16 at a time; slowest: SpeedStanding 0s, SpeedStandingAccept 0s; cpu 1.5 s) / OK [ran] [tree 3f9be7cd0e50] [world c30dcdb9a4] (2026-11-23T04:31:57Z)
- (step 3) `python3 plugin/tests/run.py test_train -k SlimGate` → exit 0 · Ran 9 tests in 3.2s (1 jobs, 16 at a time; slowest: SlimGate 2s; cpu 2.1 s) / OK [ran] [tree 27dd7c795f86] [world c30dcdb9a4] (2026-11-23T04:32:08Z)
- (step 3) `python3 plugin/tests/run.py test_measure -k Measure` → exit 0 · Ran 29 tests in 9.6s (29 jobs, 16 at a time; slowest: Measure.test_a_bad_bound_or_window_is_refused 1s, Measure.test_each_registered_name_runs_through_the_verb_under_its_own_name 0s, Measure.test_max_a_median_over_it_exits_1_and_under_it_exits_0 0s; cpu 7.7 s; waited 8 s of 10 s wall for a slot (82%), 82 s summed over jobs) / OK [ran] [tree 27dd7c795f86] [world c30dcdb9a4] (2026-11-23T04:32:19Z)
- (step 3) `python3 plugin/tests/run.py test_lane_brief` → exit 0 · Ran 63 tests in 38.8s (34 jobs, 16 at a time; slowest: SizeCap 3s, WorkingSet 3s, DependencyMerged 2s; cpu 53.8 s) / OK [ran] [tree 27dd7c795f86] [world c30dcdb9a4] (2026-11-23T04:33:03Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k SpeedStanding` → exit 0 · Ran 9 tests in 2.1s (2 jobs, 16 at a time; slowest: SpeedStanding 1s, SpeedStandingAccept 0s; cpu 1.7 s) / OK [ran] [tree 7a5428b61e07] [world c30dcdb9a4] (2026-11-23T04:34:14Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k SpeedStanding` → exit 0 · Ran 9 tests in 2.5s (2 jobs, 16 at a time; slowest: SpeedStanding 1s, SpeedStandingAccept 0s; cpu 1.8 s) / OK [ran] [tree 206a1d1f2860] [world c30dcdb9a4] (2026-11-23T04:35:57Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k SpeedStanding` → ✗ exit 1 · Ran 17 tests in 2.9s (2 jobs, 16 at a time; slowest: SpeedStanding 1s, SpeedStandingAccept 1s; cpu 1.9 s) / FAILED (2 classes: test_lanes.SpeedStanding, test_lanes.SpeedStandingAccept) [ran] [tree e0895ff32334] [world c30dcdb9a4] (2026-11-23T04:39:58Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k SpeedStanding` → exit 0 · Ran 17 tests in 4.1s (2 jobs, 16 at a time; slowest: SpeedStanding 1s, SpeedStandingAccept 1s; cpu 2.1 s) / OK [ran] [tree 542b81252b88] [world c30dcdb9a4] (2026-11-23T04:41:12Z)
- (step 3) `python3 plugin/tests/run.py test_train -k SlimGate` → exit 0 · Ran 9 tests in 12.7s (9 jobs, 16 at a time; slowest: SlimGate.test_slim_a_live_train_hands_its_changed_files_to_the_shape_and_timing_phases 1s, SlimGate.test_slim_a_train_that_touches_no_hook_loaded_file_runs_no_bench 0s, SlimGate.test_slim_with_no_hook_map_a_docs_only_train_runs_no_bench_but_a_plugin_file_does 0s; cpu 3.6 s; waited 10 s of 13 s wall for a slot (82%), 41 s summed over jobs) / OK [ran] [tree 542b81252b88] [world c30dcdb9a4] (2026-11-23T04:41:31Z)
- (step 4) `python3 plugin/tests/run.py test_lane_brief` → exit 0 · Ran 63 tests in 110.6s (35 jobs, 16 at a time; slowest: SizeCap 3s, WorkingSet 3s, AlreadyTrue.test_a_vacuous_verify_never_closes_a_task 2s; cpu 57.3 s; waited 67 s of 111 s wall for a slot (61%), 935 s summed over jobs; left free slots to others: a priority run 11 s of 111 s wall) / OK [ran] [tree 542b81252b88] [world c30dcdb9a4] (2026-11-23T04:43:25Z)
- (step 5) `python3 plugin/tests/run.py test_left_out` → exit 0 · Ran 4 tests in 11.0s (1 jobs, 16 at a time; slowest: LeftOut 0s; cpu 7.7 s) / OK [ran] [tree 542b81252b88] [world c30dcdb9a4] (2026-11-23T04:43:39Z)
- (step 6) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 143 tests in 44.7s (42 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 15s, DocsProof 4s, DocsImpactResolve 4s; cpu 44.0 s; waited 16 s of 45 s wall for a slot (37%), 102 s summed over jobs) / OK [ran] [tree 542b81252b88] [world c30dcdb9a4] (2026-11-23T04:44:27Z)
- (step 7) `python3 plugin/tests/run.py test_lanes -k SpeedStanding` → exit 0 · Ran 17 tests in 2.5s (2 jobs, 16 at a time; slowest: SpeedStanding 1s, SpeedStandingAccept 1s; cpu 2.1 s) / OK [ran] [tree c68ba6a0dfb6] [world c30dcdb9a4] (2026-11-23T04:45:22Z)
- (step 8) `python3 plugin/tests/run.py test_train -k SlimGate` → exit 0 · Ran 9 tests in 3.2s (9 jobs, 16 at a time; slowest: SlimGate.test_slim_a_live_train_hands_its_changed_files_to_the_shape_and_timing_phases 1s, SlimGate.test_slim_a_train_that_touches_no_hook_loaded_file_runs_no_bench 0s, SlimGate.test_slim_two_lanes_each_under_the_footprint_ratchet_are_held_when_the_merged_tree_crosses_it 0s; cpu 3.5 s) / OK [ran] [tree c68ba6a0dfb6] [world c30dcdb9a4] (2026-11-23T04:45:27Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c31019a0af1b] (2026-11-25T11:21:53Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree c31019a0af1b] (2026-11-25T19:19:52Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree cfe6153ecb7b] (2026-11-26T03:24:56Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree cfe6153ecb7b] (2026-11-26T03:24:56Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree fadca05e9e46] (2026-11-26T03:26:54Z)
- (audit adversary) `fm audit run (findings deferred to T-6886)` → ok [tree fadca05e9e46] (2026-11-26T03:26:54Z)
- (audit edge) `fm audit run (findings deferred to T-6886)` → ok [tree fadca05e9e46] (2026-11-26T03:26:55Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 1f331584fea2] (2026-11-26T03:45:48Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ad71ed0f3ed9] (2026-11-26T03:47:23Z)
- (audit intent) `fm audit run (findings deferred to T-6890)` → ok [tree ad71ed0f3ed9] (2026-11-26T03:47:23Z)
- (audit adversary) `fm audit run (findings deferred to T-6890)` → ok [tree ad71ed0f3ed9] (2026-11-26T03:47:23Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k SpeedStanding` → ✗ exit 1 · Ran 42 tests in 11.2s (2 jobs, 16 at a time; slowest: SpeedStandingAccept 9s, SpeedStanding 1s; cpu 11.1 s) / FAILED (2 classes: test_lanes.SpeedStandingAccept, test_lanes.SpeedStanding) [ran] [tree 5938b44c8b4c] [world c30dcdb9a4] (2026-11-26T03:52:26Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k SpeedStandingAccept` → ✗ exit 1 · Ran 30 tests in 8.7s (1 jobs, 16 at a time; slowest: SpeedStandingAccept 8s; cpu 8.3 s) / FAILED (1 classes: test_lanes.SpeedStandingAccept) [ran] [tree 5938b44c8b4c] [world c30dcdb9a4] (2026-11-26T03:52:26Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k SpeedStanding` → exit 0 · Ran 42 tests in 4.3s (31 jobs, 16 at a time; slowest: SpeedStandingAccept.test_each_blocking_call_on_a_hook_path_blocks_accept 2s, SpeedStandingAccept.test_the_other_ways_to_start_or_wait_a_child_block_too 2s, SpeedStandingAccept.test_a_star_import_of_a_spawning_module_on_a_hook_path_blocks_accept 1s; cpu 22.5 s) / OK [ran] [tree 643e378f579b] [world c30dcdb9a4] (2026-11-26T19:51:21Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k SpeedStandingAccept` → exit 0 · Ran 30 tests in 4.4s (30 jobs, 16 at a time; slowest: SpeedStandingAccept.test_each_blocking_call_on_a_hook_path_blocks_accept 2s, SpeedStandingAccept.test_the_other_ways_to_start_or_wait_a_child_block_too 2s, SpeedStandingAccept.test_a_form_feed_or_separator_inside_a_hook_line_does_not_hide_the_call 1s; cpu 21.3 s) / OK [ran] [tree 643e378f579b] [world c30dcdb9a4] (2026-11-26T19:51:21Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d5c4b392c)` → as recorded before the merge, after lane tip d5c4b392c [tree 643e378f579b] (2026-11-26T19:51:21Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d5c4b392c)` → as recorded before the merge, after lane tip d5c4b392c [tree 643e378f579b] (2026-11-26T19:51:21Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d5c4b392c)` → as recorded before the merge, after lane tip d5c4b392c [tree 643e378f579b] (2026-11-26T19:51:21Z)
## Log
- 2026-11-23T04:23:23Z created
- 2026-11-23T04:25:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6168.builder.md
- 2026-11-23T04:25:48Z focused
- 2026-11-23T04:25:48Z predicted from its closes: 39 min, 1 attempt(s)
- 2026-11-23T04:36:21Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T04:46:22Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T04:46:23Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-25T11:16:13Z focused
- 2026-11-25T12:25:20Z lane pilot: reviewed at 9db2cfac7b0b, changes needed: waiting for the builder's next commit
- 2026-11-25T19:25:59Z lane pilot: reviewed at 056185549383, changes needed: waiting for the builder's next commit
- 2026-11-25T21:01:49Z lane pilot: reviewed at 1e079f20c83c, changes needed: waiting for the builder's next commit
- 2026-11-25T23:28:25Z lane pilot: reviewed at 4e6a3360e3f1, changes needed: waiting for the builder's next commit
- 2026-11-26T03:26:29Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-26T03:34:23Z land: parked: conflicts with foreman/build: ANDON.md, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py
- 2026-11-26T03:44:49Z lane pilot: a headless agent resolved the merge conflict; it returns to the review
- 2026-11-26T03:51:55Z merged worktree-agent-a48b4e590ed7b8cdb in merge train
- 2026-11-26T03:52:26Z land: close refused: T-6168 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_lanes -k SpeedStanding → ✗ exit 1 · Ran 42 tests in 11.2s (2 jobs, 16 at a time; slowest: SpeedStandingAccept 9s, SpeedStanding 1s; cpu 11.1 s) / FAILED (2 classes: test_lanes.SpeedStandingAccept, test_lanes.SpeedStanding); test_lanes.SpeedStandingAccept; test_lanes.SpeedStanding; ac 2: python3 plugin/tests/run.py te… @ 7cfe7c8670fe d5c4b392c 067df1da45ef
- 2026-11-26T19:51:32Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-26T19:51:37Z done
- 2026-11-26T19:51:37Z land: close commit pending
- 2026-11-26T19:51:59Z committed 59246f0f0 (1 file)
- 2026-11-26T19:52:00Z land: close committed
- 2026-11-26T19:52:00Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a48b4e590ed7b8cdb
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5736 [FEATURE M, planned, 3 steps] `sampo measure cpu-per-lane`: CPU core-minutes per merged lane each day, split by where…
- T-5513 [FEATURE M, planned, 4 steps] FEATURE: prevent merge conflicts instead of resolving them: (1) measure which files…
- T-6158 [FEATURE M, active, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
## Close fields
CHANGELOG: Speed is a standing criterion: a train records each lane's brief-to-merge stages, class times divide by load, a detached Popen on a hook path passes with a note, and accept prints and logs its speed note (T-6168).
TITLE: Speed review round: stage times, load-safe class flags, detached Popen notes, accept's speed note logged (T-6168)
LESSON: A timing flag must compare like with like: divide wall time by host load before judging it, and read stage times the task log already stamps rather than measuring again.
NUMBERS: speed_brief 50.7 → 56.6 µs per call over 43 files (code unchanged, load noise); train record write +0.8 ms per land (lane_stages 0.48 ms per lane, lane_speed_flags 0.33 ms per train; string work, no subprocess).
DOCS: none: the speed lines live in the brief and the SpeedStanding tests; the note wording is `lanes.SPEED_NOTE`.
LENSES: cost: ~0.8 ms per land × ~100 agents, no subprocess; error: a missing log stage yields no flag, and an OSError in load reads as 0.0 (fails open for the timing, not for the accept); races: all reads are of finished task logs at land close; test: test_a_class_whose_wall_doubles_under_3x_load_with_cpu_steady_files_nothing fails without the load division; input: task-log text is parsed by regex and never executed, and the scanner reads only the diff's "+" lines.
## Measurements
speed_brief 50.7 → 56.6 µs per call over 43 files (code unchanged, load noise); train record write +0.8 ms per land (lane_stages 0.48 ms per lane, lane_speed_flags 0.33 ms per train; string work, no subprocess).
## Lessons
- A timing flag must compare like with like: divide wall time by host load before judging it, and read stage times the task log already stamps rather than measuring again.
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/lanepilot.py
- plugin/agents/fm-reviewer.md
- .fm-scratch/time_speed.py
- .fm-scratch/time_lanes.py
- ANDON.md
- plugin/lib/sampo/cli.py
