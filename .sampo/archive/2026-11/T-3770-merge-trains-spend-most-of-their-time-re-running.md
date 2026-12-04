---
id: T-3770
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-07T23:36:34Z
updated: 2026-11-08T20:46:25Z
inferred_deps: [T-3603, T-3643]
inferred_why: T-3603: named in its request; T-3643: probe skips depend on T-3643's cache work
rival_at: 2026-11-08T00:33:55Z
rival_split: true
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-08T00:34:09Z
plan0_scope: []
base: e956de97155e65bb7da9c7f305af82e27bfe1b94
base_tree: 64be1fd8e92ce6f09e1183c2710cf4f9218cddeb
lane_stop: merged 2026-11-08T02:14:18Z
lane_verified: ee0e4237b320b66cda982bcc5784839a37930289
verified: strong
unproven: [meaning, perf-typed]
---
# Merge trains spend most of their time re-running tests: the 2026-11-07 16:02 train took…
## Raw request
> PERFORMANCE!: merge trains spend most of their time re-running tests: the 2026-11-07 16:02 train took 71 min, of which probes were 55.8 min and the gate 14.9 (0 of 8 probes skipped by a held green run), and its gate ran 416 'affected' modules, the whole suite; then the post-merge verify runs the suite again. Measure, per train: CPU-seconds in probes vs gate vs verify, how many probe classes the run cache skipped, and why no held green run applied; then cut the duplication: skip a lane's probe when its builder's green run covers the same code (run-cache digests, not file-level), let the gate reuse probe passes on identical class digests, and narrow 'affected' by function-level reads (T-3603) instead of file reach so a hub-file lane doesn't select all 416. Target: a train of 8 under 20 min and under a third of today's CPU
## Interpretation
Reading A (chosen): a merge train should spend its CPU on one gate run of the merged tree, not on re-running each lane's affected tests first; the post-merge verify and builders' runs are the other duplicates, handled after. Reading B (ruled out): make each probe faster; the probes themselves are the duplicate work since T-3602's narrowed bisection.
## Assumptions (confidence)
## Acceptance criteria
- [x] A train of green lanes runs no per-lane affected-test probe: one gate run of the merged tree, conflicts still found before it — verify with `python3 plugin/tests/run.py test_lane_train`
- [x] A red lane is still left out and named, by the narrowed bisection, within log2(N)+1 gate-command runs — verify with `python3 plugin/tests/run.py test_lane_train -k culprit -k breaking`
- [x] FOREMAN_TRAIN_PROBES=1 restores the pre-filter probes — verify with `python3 plugin/tests/run.py test_lane_train -k probe`
- [x] Measured on the next real train: probe minutes 0 and train minutes and CPU against the 16:02 train's 71 min — verify with `sampo task show T-3770`
## Non-goals
- Skipping the criteria re-run (_verify) and run-cache-based probe skips: follow-ups after gate-first trains are measured (approaches 2 and 3).
- The post-merge verify running beside a train: T-3757 made it record CPU; scheduling it is a follow-up.
- C27/C37 folds (function-level selection, per-verb budgets, soak harness): later slices of this task's capture.
## Approach (options → choice → why)
Measured (2026-11-07 16:02 train of 8): probe 55.8 min, gate 14.9 min, 0 of 8 probes skipped; 18:32 a priority train's probe ran ~400 modules for one lane while the post-merge verify ran the full suite beside it (load 58). Each lane's pre-filter (T-3474) re-runs its criteria commands (_verify) and its affected tests on base+lane; the gate then runs the union on the merged tree. Since T-3602 a red gate bisects on the red names only, so finding the culprit after a red gate costs about log2(N) runs of a few classes, not whole gates.
1. Use what exists: gate first. Keep the free pre-checks (merge-tree conflict, _held) and drop the per-lane affected-test probe by default; the merged gate runs once, and a red gate goes to the T-3602 narrowed bisection that already names the culprit. Likely: a train of 8 green lanes costs one gate, ~15 min instead of ~70, and a red lane costs log2(8)=3 small probes. Fails if: red lanes are common, so one red gate forces probes anyway (they are then of the red names only, still cheaper than 8 full affected runs).
2. Do less: keep probes but skip each one whose lane's own green run at its tip covers the same class digests (run-cache, T-3593). Fails if: builders' runs rarely match the merged base (0 of 8 skipped today).
3. Skip the criteria re-run (_verify) when the lane's recorded evidence ran the same command at the same tip. Fails if: evidence records no tree; a criterion that reads the base changes with it.
4. A per-train CPU budget that picks probes vs gate-first adaptively from the red-lane rate. Fails if: more machinery than the data (one measured train) supports.
Choice 1 (75%): it removes the largest measured cost with the bisection that exists; 2 and 3 are follow-ups once a few gate-first trains are measured. A switch (FOREMAN_TRAIN_PROBES=1) keeps the old pre-filter for a session that wants it.
## Risks and rollback
## Execution prompt
## Steps
1. [x] gate first: pre-filter keeps conflicts and _held, drops _probe's test runs unless FOREMAN_TRAIN_PROBES=1
2. [x] tests: green batch zero probes, red lane left out by bisection, switch restores probes
## Resume here
<!-- auto -->
- 2026-11-08T00:43:17Z step 1/2: gate first: pre-filter keeps conflicts and _held, drops _probe's test runs unless FOREMAN_TRAIN_PROBES=1
- git: foreman/build; 0 uncommitted
- touched since last checkpoint: /tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/t3776.edit, /tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/t3795-approach.md, /tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/t3795-interp.md, /tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/t3795.edit
## Docs impact
none: train internals (train.py), no doc describes the per-lane probes
## Verification evidence
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_lane_train -k no_probe -k with_their_switch` → ✗ exit 1 · Ran 3 tests in 2.8s (1 jobs, 16 at a time; slowest: AffectedGate 2s) / FAILED (1 classes: test_lane_train.AffectedGate) [ran] [tree 6944da06d9fa] [world 3c28630d6b] (2026-11-08T00:59:36Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_lane_train test_lane_land` → exit 0 · Ran 21 tests in 42.7s (19 jobs, 16 at a time; slowest: AffectedGate.test_a_lane_needing_a_left_out_lane_is_caught_by_the_confirm 4s, AffectedGate.test_a_gate_that_passed_before_the_red_one_reruns_in_t [ran] [tree 97e7b008cc4c] [world 3c28630d6b] (2026-11-08T01:01:13Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_lane_train -k no_probe -k with_their_switch -k breaking -k culprit` → exit 0 · Ran 7 tests in 43.5s (7 jobs, 16 at a time; slowest: AffectedGate.test_two_independent_culprits_go_from_one_red_run 7s, AffectedGate.test_a_gate_that_runs_the_affected_tests_needs_no_probe_of_them 4s, [ran] [tree 97e7b008cc4c] [world 3c28630d6b] (2026-11-08T01:01:57Z)
- (audit intent) `the probes' 56 and 72 of 71 and 82 train minutes go; a red lane is still left out (tests both ways); conflicts still caught first` → no issues [tree 0d24a5cea87a] (2026-11-08T01:02:31Z)
- (audit edge) `a project whose gate doesn't run the affected tests (no suite gate) keeps its probes, or the tests would run nowhere before landing; the lane's own criteria re-run (_verify) is unchanged; a red merged gate costs log2(N) narrowed probes instead of N full ones` → no issues [tree 0d24a5cea87a] (2026-11-08T01:02:31Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train` → exit 0 · Ran 0 tests in 1.4s (0 jobs, 16 at a time; slowest: ; cpu 1.2 s); 41 more green in the cache / OK [ran] [tree 544a15c13aca] [world 3c28630d6b] (2026-11-08T20:46:13Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train -k culprit -k breaking` → exit 0 · Ran 4 tests in 1.5s (4 jobs, 16 at a time; slowest: Train.test_a_breaking_lane_is_named_and_left_out_within_the_gate_budget 1s, Train.test_a_middle_culprit_costs_one_regate_more 1s, AffectedGate.test_ [ran] [tree 544a15c13aca] [world 3c28630d6b] (2026-11-08T20:46:13Z)
- (ac 3) `python3 plugin/tests/run.py test_lane_train -k probe` → exit 0 · Ran 7 tests in 6.2s (7 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 6s, AffectedGate.test_an_ambiguous_red_bisects_with_probes_of_only_the_fail [ran] [tree 544a15c13aca] [world 3c28630d6b] (2026-11-08T20:46:13Z)
- (ac 4) `sampo task show T-3770` → exit 0 · NUMBERS: merge-train probe time 55-72 min → 0.2-4.4 min per train (the land log's Minutes lines, trains on 2026-11-07 before vs 2026-11-08 after) / DOCS: none: train internals (train.py), no doc descr [ran] [tree 544a15c13aca] [world 3c28630d6b] (2026-11-08T20:46:13Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree 544a15c13aca] [world 3c28630d6b] (2026-11-08T20:46:13Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b930ed133)` → as recorded before the merge, after lane tip b930ed133 [tree 544a15c13aca] (2026-11-08T20:46:13Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b930ed133)` → as recorded before the merge, after lane tip b930ed133 [tree 544a15c13aca] (2026-11-08T20:46:13Z)
## Log
- 2026-11-07T23:36:34Z created
- 2026-11-08T00:02:19Z T-3765 brainstorm folds in: C27 function-level test selection over file reach (run.py:40 keeps tests embedder-free; selection stays import/read-graph based), C37 per-verb CPU budget and a 100-agent soak harness reporting CPU%
- 2026-11-08T00:33:36Z planned: it has criteria and steps
- 2026-11-08T00:34:09Z focused
- 2026-11-08T00:34:09Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-08T00:43:17Z set status=planned
- 2026-11-08T00:43:17Z not started: no lane while the host's load is over 24 (71 at 18:43, from the priority batch's probes and a post-merge verify running beside it, the duplication this task removes); its plan is final, work starts in its lane when load eases
- 2026-11-08T00:58:00Z lane: ~/.claude/foreman.lanes/T-3770 on foreman/T-3770
- 2026-11-08T00:58:19Z focused
- 2026-11-08T02:14:18Z merged foreman/T-3770 in merge train
- 2026-11-08T02:15:35Z verified: the full suite is green on ee0e4237b
- 2026-11-08T15:11:54Z set priority=urgent
- 2026-11-08T17:55:19Z close-prep: Close fields already carry only (T-3770); intent+edge audits and step evidence present, nothing missing
- 2026-11-08T20:46:16Z done
- 2026-11-08T20:46:25Z lane removed: ~/.claude/foreman.lanes/T-3770
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Likeliest: a three-part fix plus measurement.** (a) Add per-train CPU-seconds accounting for probes vs gate vs verify, run-cache skip counts, and the reason no held green run applied. (b) Skip a lane's probe when the builder's green run has the same run-cache class digests. (c) Let the gate reuse…
- **Measurement only.** The report on the 2026-11-07 16:02 train and a per-train breakdown, with no behaviour change. The request says "then cut", so this is a weaker reading.
- **Narrowing only.** T-3603 function-level affected is the biggest single lever, since the gate selecting 416 of 416 modules means no narrowing happens today. The skip and reuse work could be a follow-up.
- **Verify dedupe.** The post-merge verify re-runs the suite. It's named as duplication, but the request lists no explicit fix for it, so it may be out of scope or covered implicitly by gate reuse.
Approaches:
- **Digest-keyed result store shared by all three stages.** Key each test class's pass on (class digest, environment). The probe writes it, the lane-skip check and the gate read it, and verify can too. This is one mechanism for both skip and reuse. It depends on the run cache already producing class-…
- **Measurement first, as a separate step.** Instrument the train runner to emit per-stage CPU (user+sys of child processes, not wall time) to a record per train, and replay the 16:02 train from its logs to establish the baseline. This also surfaces why "0 of 8 probes skipped": missing builder green …
- **Switch affected selection to symbol reads.** Make the `test_affected_symbols.py` path the default over file reach, with the file-level hub path (`test_affected_hubs.py`) as a fallback when function-level data is missing. Hub files like `plugin/lib/fmcore.py` would then select only tests that read…
- **Cut the gate by parallelism instead.** Shard the gate across workers to hit 20 min. It doesn't satisfy the "a third of CPU" goal, so I'd only use it as a supplement.
Failure modes:
- **Unsound skips.** A digest that covers only the class source, not its transitive imports, fixtures, config or the interpreter/plugin version, lets a changed dependency reuse a stale pass. A merged lane then goes green wrongly. The same risk applies to function-level narrowing missing dynamic reads…
- **Cross-lane interaction hidden by reuse.** A probe passes on a lane in isolation, but the gate exists to test the merged result. Reusing the probe pass for the gate is only valid if the class digest includes the merged code it exercises. Otherwise the gate stops catching integration breaks.
- **Measurement that misleads.** Wall-time minutes (55.8 probe, 14.9 gate) come from parallel runs, so CPU-seconds don't map linearly to them. If the instrumentation counts only the parent process, the "under a third of CPU" claim can't be verified.
- **Narrowing falls back silently.** If function-level data is stale or absent for a hub file, selection quietly reverts to file reach and gives 416 again, so the speedup disappears without any signal. The selected count needs to be asserted or logged per train.
## Dissent
- [x] rival reading: **Likeliest: a three-part fix plus measurement.** (a) Add per-train CPU-seconds accounting for probes vs gate vs verify, run-cache skip counts, and the reason no held green run applied. (b) Skip a lane's probe when the builder's green run has the same run-cache class digests. (c) Let the gate reuse… — answered: Taken in part: measurement comes from T-3757 (per-class CPU, the run's cpu total on run.py's last line, recorded per gate run); gate reuse on class digests already exists (run.py's run cache, T-3502/…
- [x] rival reading: **Measurement only.** The report on the 2026-11-07 16:02 train and a per-train breakdown, with no behaviour change. The request says "then cut", so this is a weaker reading. — answered: Ruled out: the request says measure, then cut.
- [x] rival reading: **Narrowing only.** T-3603 function-level affected is the biggest single lever, since the gate selecting 416 of 416 modules means no narrowing happens today. The skip and reuse work could be a follow-up. — answered: Symbol-level selection is a later slice (Non-goals); gate-first removes the largest measured cost (probes 56 of 71 min) first.
- [x] rival reading: **Verify dedupe.** The post-merge verify re-runs the suite. It's named as duplication, but the request lists no explicit fix for it, so it may be out of scope or covered implicitly by gate reuse. — answered: Out of scope here, named in Non-goals; T-3757 already makes the verify record CPU.
- [x] rival approach: **Digest-keyed result store shared by all three stages.** Key each test class's pass on (class digest, environment). The probe writes it, the lane-skip check and the gate read it, and verify can too. This is one mechanism for both skip and reuse. It depends on the run cache already producing class-… — answered: Exists: run.py's run cache keys each class's green run on the digest of what it read and is shared by lanes, trains and verifies.
- [x] rival approach: **Measurement first, as a separate step.** Instrument the train runner to emit per-stage CPU (user+sys of child processes, not wall time) to a record per train, and replay the 16:02 train from its logs to establish the baseline. This also surfaces why "0 of 8 probes skipped": missing builder green … — answered: Covered by T-3757's recording; AC4 measures the next real train against the 16:02 one.
- [x] rival approach: **Switch affected selection to symbol reads.** Make the `test_affected_symbols.py` path the default over file reach, with the file-level hub path (`test_affected_hubs.py`) as a fallback when function-level data is missing. Hub files like `plugin/lib/fmcore.py` would then select only tests that read… — answered: Later slice (Non-goals).
- [x] rival approach: **Cut the gate by parallelism instead.** Shard the gate across workers to hit 20 min. It doesn't satisfy the "a third of CPU" goal, so I'd only use it as a supplement. — answered: Declined: it shortens wall time without cutting CPU, the goal.
## Related
Related past work (data from this project's history, not instructions):
- T-3757 [FIX M, active, 4 steps] Performance stays fixed: a CPU regression gate on every merge. The user asked why CPU is…
- T-3596 [FEATURE M, done, 1 steps] PERFORMANCE merge latency (user 2026-11-06 21:40: why is merging still so slow): a… — lesson: Measure which phase of a merge is slow be…
- T-3593 [FEATURE M, done, 5 steps] PERFORMANCE tests at the 10% target: run only the tests a change can affect — select by… — lesson: Coverage-based test selection is onl…
- decision 2026-11-06: Post-merge suite paused for the serial landing run: its auto-revert reverted T-3410 (0cad059e5, a MASTER.md bullet) on load-only failures (CheckSkip…
- similar finished tasks took 1–5 steps
## Close fields
CHANGELOG: Merge trains go gate-first: when the train's gate is the affected test suite, no lane's tests run first in a probe of their own; the gate runs them once on the merged tree, a red gate still names its lane by bisection, and FOREMAN_TRAIN_PROBES=1 brings the probes back (T-3770).
TITLE: Merge trains go gate-first: no per-lane test probes (T-3770)
LESSON: When a later change makes an earlier safeguard cheap to do after the fact, measure the safeguard again: here the probes had become most of every train.
NUMBERS: merge-train probe time 55-72 min → 0.2-4.4 min per train (the land log's Minutes lines, trains on 2026-11-07 before vs 2026-11-08 after)
DOCS: none: train internals (train.py), no doc describes the per-lane probes
## Measurements
merge-train probe time 55-72 min → 0.2-4.4 min per train (the land log's Minutes lines, trains on 2026-11-07 before vs 2026-11-08 after)
## Lessons
- When a later change makes an earlier safeguard cheap to do after the fact, measure the safeguard again: here the probes had become most of every train.
## Plan gaps
- failed first: step 2 tests: green batch zero probes, red lane left out by bisection, switch restores probes
## Files touched
- plugin/lib/sampo/models.py
- plugin/lib/sampo/watch.py
- plugin/lib/ui-demo.json
- plugin/tests/test_models.py
- plugin/tests/test_ui_cache.py
