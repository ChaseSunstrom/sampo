---
id: T-5050
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-18T21:34:17Z
updated: 2026-11-22T11:38:19Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 42
predict_attempts: 1
plan0_at: 2026-11-18T21:35:56Z
plan0_scope: []
reviewed_tip: 45c02fabb096b9770f1ce36013c5bd563d1753e5
lane_stop: merged 2026-11-22T08:00:12Z
accepted_at: 1795321739.6
verified: strong
unproven: [perf-typed]
---
# Train gate starves behind builder test runs
## Raw request
> Train gate starves behind builder test runs
## Interpretation
Reading 1 (chosen): the train gate (a non-small SAMPO_SLOT_PRIORITY=1 cpu_slot) must keep first claim on freed ordinary slots for its whole wait; DEFER_MAX/defer_for keep bounding only ordinary prio- markers (a small priority run, tests marking prio- by hand). Gap: cpu_slot line ~221 ends every non-prio run deferral after DEFER_MAX=300 s (_DEFER first / defer), so a gate waiting 78 min drew 1/N after 5 min (run.py:218-226, 288, 400). Reading 2 (ruled out): lift DEFER_MAX for every prio marker, because test_run_lend (test_a_bounded_deferral..., each_priority_episode...) and test_slot_priority assert the DEFER_MAX bound for plain prio- markers (T-4247/T-4789) and a lane run under a deadline must not wait a long priority wait out.
## Assumptions (confidence)
## Acceptance criteria
- [x] A priority (gate) run waiting beside many ordinary waiters takes freed ordinary slots before them for its whole wait, not only DEFER_MAX; a lane run under a deadline still gets the reserve/express slots — verify with `python3 plugin/tests/run.py test_slot_priority`
- [x] Existing slot-rule tests stay green (T-3614, T-4247, T-4536, T-4570, T-4685, T-4688, T-4789) — verify with `python3 plugin/tests/run.py test_slots test_run_lend test_run_small_slot test_run_cpu test_run_wait_wall test_run`
## Non-goals
## Approach (options → choice → why)
1) mark the gate: in cpu_slot a prio run that is not small writes its marker with suffix -g (_mark suffix param, run.py:769; _waiter_pids already reads kind prio by prefix); a non-prio pass that sees a live prio-*-g marker (new helper _gate_waiting, beside _prio_waiting) defers under the same conditions (not fair or _holding() or _prio_first) but ignoring now_m<defer and the _DEFER DEFER_MAX bound, ending only with the gate (its marker dies with it) or the runs own wait; small runs still take the fast/reserve slots first and narrow runs the extra slots without deferring (run.py:205,242), so a builders narrow run is not NOT_STARTED; likely outcome: gate gets its first slot at the next free one, then owes others theirs (T-4789 holding rule), all earlier tests green since their markers are plain prio-. 2) do less: raise DEFER_MAX to 3600 -- fails if: test_run_lend/test_slot_priority assert DEFER_MAX bound and a lane run waits a whole gate. 3) a slot reserved for the gate or a cap on ordinary waiters holding slots -- fails if: it shrinks the 8-slot pool for every builder run all day and needs holder bookkeeping (T-4650 reserve is already for small runs; T-4688 share yield exists). Choice 1 (85%): bounded by first slot only, touches one condition, keeps narrow/small paths. Tests: add to test_slot_priority.py a failing test first (gate marker prio-..-g, DEFER_MAX patched to 0.3, ordinary run still deferred past it; plain prio- marker still ends at DEFER_MAX; small and narrow runs still get reserve slots). Run only test_slot_priority and run.py modules: python3 plugin/tests/run.py test_slot_priority test_slots test_run_lend test_run_small_slot test_run_cpu test_run_wait_wall test_run; never the whole suite.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_run.py, docs/map/ops-1.md, plugin/tests/test_run_cache.py, plugin/tests/test_slots.py, plugin/lib/sampo/core.py; past FIXes T-3246.
## Execution prompt
## Steps
1. [x] Failing test: a priority waiter beside many ordinary waiters gets freed slots first for as long as it waits
2. [x] Change cpu_slot so a gate keeps first claim on freed slots
## Resume here
## Docs impact
none: the rule is in cpu_slot's docstring and the GATE_SUFFIX comment; no user-facing command changed.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_slot_priority -k GateKeepsFirstClaim` → ✗ exit 1 · Ran 5 tests in 5.9s (1 jobs, 8 at a time; slowest: GateKeepsFirstClaim 2s; cpu 3.0 s) / FAILED (1 classes: test_slot_priority.GateKeepsFirstClaim) [ran] [tree db178a11843d] [world c30dcdb9a4] (2026-11-18T21:38:14Z)
- (step 2) `python3 plugin/tests/run.py test_slot_priority` → exit 0 · Ran 20 tests in 15.6s (3 jobs, 8 at a time; slowest: LowYieldsToBuilders 4s, GateKeepsFirstClaim 4s, HeldSlotsAreRecorded 0s; cpu 4.8 s; waited 6 s of 16 s wall for a slot (38%), 11 s summed over jobs) / OK [ran] [tree 0bcd7daf084b] [world c30dcdb9a4] (2026-11-18T21:38:58Z)
- (ac 2) `python3 plugin/tests/run.py test_slots test_run_lend test_run_small_slot test_run_cpu test_run_wait_wall test_run` → exit 0 · Ran 445 tests in 1323.1s (195 jobs, 8 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 41s, Stream.test_the_post_merge_verify_does_not_sit_at_zero_jobs_beside_a_stream_of_ordinary_runs 14s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 14s; cpu 259.3 s; waited 1304 s of 1323 s wall for a slot (99%), 9418 s summed over jobs; left free slots to others: a priority run 3 s of 1323 s wall) / OK [ran] [tree 0bcd7daf084b] [world c30dcdb9a4] (2026-11-18T22:01:05Z)
- (ac 1) `python3 plugin/tests/run.py test_slot_priority` → exit 0 · Ran 0 tests in 4.6s (0 jobs, 8 at a time; slowest: ; cpu 2.2 s); 20 more green in the cache / OK [ran] [tree 0bcd7daf084b] [world c30dcdb9a4] (2026-11-18T22:01:18Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_slot_priority test_slot_priority test_slot_priority` → exit 0 · Ran 20 tests in 9.9s (3 jobs, 8 at a time; slowest: LowYieldsToBuilders 4s, GateKeepsFirstClaim 4s, HeldSlotsAreRecorded 1s; cpu 1.5 s) / OK [ran] [tree 0bcd7daf084b] [world c30dcdb9a4] (2026-11-18T22:01:32Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_a182b0a6-5a8-2 && python3 plugin/tests/run.py test_run_lend test_slot_priority test_slots 2>&1 | tail -8` → exit 0 · Ran 108 tests in 335.0s (25 jobs, 8 at a time; slowest: Stream.test_the_post_merge_verify_does_not_sit_at_zero_jobs_beside_a_stream_of_ordinary_runs 16s, Stream.test_a_priority_run_keeps_more_than_half_the_pool_beside_two_streams_of_short_runs 12s, Scenario.test_with_the_switch_off_the_second_run_waits_for_the_queue_as_before 10s; cpu 23.4 s; waited 314 s of 335 s wall for a slot (94%), 1555 s summed over jobs) / OK [ran] [tree 52276d1c489b] [world c30dcdb9a4] (2026-11-18T23:00:12Z)
- (step 2) `python3 plugin/tests/run.py test_run_lend test_slot_priority test_slots` → exit 0 · Ran 2 tests in 23.5s (2 jobs, 8 at a time; slowest: Scenario.test_with_the_switch_off_the_second_run_waits_for_the_queue_as_before 10s, Scenario.test_a_second_run_gets_a_slot_within_a_jobs_length_and_both_progress 8s; cpu 5.9 s); 106 more green in the cache / OK [ran] [tree 52276d1c489b] [world c30dcdb9a4] (2026-11-18T23:00:37Z)
- (audit intent) `Read diff and run.py cpu_slot/_prio_waiting/_mark/defer_for; traced a gate marker through the new tests; review fixes added gate-holding tests and a GATE_MAX bound` → ok: whole-wait deferral to a gate met; small/narrow keep the reserve; non-small lane run under a deadline now bounded by min(wait/2, GATE_MAX), tested [tree 5594a56bf914] (2026-11-18T23:01:06Z)
- (audit adversary) `Followed marker names through _waiter_pids/_prio_waiting/tidy_slots/_mark (O_EXCL|O_NOFOLLOW, flock), folder 0700 uid checks, env spoofing, stale markers, stopped gate` → ok: spoofing needs same uid; -g suffix cannot come from hex part; stale markers die with the process; stopped gate now bounded by GATE_MAX [tree 5594a56bf914] (2026-11-18T23:01:06Z)
- (audit edge) `Checked no-flock/CI, corrupt or empty folder, two sessions, same-pid test threads, gate holding a slot` → ok: no new crash path; folder errors fail to no gate; gate-holding-slot cases now tested [tree 5594a56bf914] (2026-11-18T23:01:07Z)
- (audit operator) `Multiplied marker-scan cost per pass, fair on/off, builders holding a slot, main-checkout sampo check as a gate` → ok with note: doubled marker scan is low cost and only while a priority marker exists; no CHANGELOG line added [tree 5594a56bf914] (2026-11-18T23:01:07Z)
- (audit maintainer) `Compared each behaviour change with its test; naming reuse of GATE_SUFFIX and SlotCase` → ok: whole-wait deferral, plain bound, -g only non-small, reserve, gate-holding and deadline cases each tested; weak shared-pid test remains a nit [tree 5594a56bf914] (2026-11-18T23:01:07Z)
- (audit intent) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Read the diff and run.py cpu_slot/_prio_waiting/_mark/_waiter_pids/_over_share/_prio_first/defer_for/run_one; traced a gate marker (-g, prio-` → changes needed (minor): criterion 1 met by reading (gate marker deferred to for the whole wait; deterministic test 1; small and narrow take reserve/express via :207 and :248). Partial: only small/narrow lane runs keep their slots; an ordinary lane run under a deadline loses T-4247's bound (finding, [tree 6a6b2117fef8] (2026-11-19T16:53:29Z)
- (audit adversary) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Followed marker names through _waiter_pids (split('-')[1], kind by startswith prio- first), _prio_waiting (startswith+endswith), tidy_slot` → ok with a low finding: the folder is 0700/uid-checked so spoofed markers need the same uid; a '-g' suffix cannot come from the hex part; stale markers die with the process (flock). A SIGSTOPped gate keeps its marker (low finding); any non-small SAMPO_SLOT_PRIORITY=1 process counts as a gate (env is [tree 6a6b2117fef8] (2026-11-19T16:53:29Z)
- (audit edge) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Checked past nits at run.py:226 (_DEFER['first'] reset when no priority waiter: still present), isdigit (tidy_slots uses isascii, _waiter_pids` → ok: no new crash path; empty/corrupt folder and listdir errors fail to 'no gate'. Gate's own-pid threads in tests exercise `_holding()` (see test weakness finding). Untested: gate holding a slot (medium finding). [tree 6a6b2117fef8] (2026-11-19T16:53:29Z)
- (audit operator) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Multiplied cost: extra listdir + open/flock per marker per pass only while a priority marker exists (about 7 passes/s per waiting class); c` → changes needed (minor): doubled marker scan (low); a main-checkout `sampo check` is now a gate for its whole wait; builders holding a slot get no extra slot while any gate waits and drop to about one each (builder's own note, matches code :228); fair off: all non-small runs idle for the gate's whole [tree 6a6b2117fef8] (2026-11-19T16:53:30Z)
- (audit maintainer) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: Compared each behaviour change with its test: whole-wait deferral (test 1 fails without it), plain marker keeps bound (test 2), -g only f` → changes needed (minor): test 3 is weak (~4% false pass, shared pid) and a gate-holding-a-slot test is missing; `leave` comments about fd numbers but keys by path (nit); `take` is defined after its first use (nit). No dead code or speculative option. [tree 6a6b2117fef8] (2026-11-19T16:53:30Z)
- (audit intent) `fm-reviewer (Sonnet) re-checked each finding of the last changes-needed review against trunk foreman/build on 2026-11-21, by file:line` → approve: only LOW findings; the gate marker is deferred for its whole wait (run.py:208, :232, GATE_SUFFIX :307); open LOW: no test for a gate holding a slot, captured [tree 4dbf069f5db2] (2026-11-22T03:09:15Z)
- (audit maintainer) `fm-reviewer (Sonnet) re-checked each finding of the last changes-needed review against trunk foreman/build on 2026-11-21, by file:line` → approve: only LOW findings; the gate marker is deferred for its whole wait (run.py:208, :232, GATE_SUFFIX :307); open LOW: no test for a gate holding a slot, captured [tree 4dbf069f5db2] (2026-11-22T03:09:15Z)
- (audit operator) `fm-reviewer (Sonnet) re-checked each finding of the last changes-needed review against trunk foreman/build on 2026-11-21, by file:line` → approve: only LOW findings; the gate marker is deferred for its whole wait (run.py:208, :232, GATE_SUFFIX :307); open LOW: no test for a gate holding a slot, captured [tree 4dbf069f5db2] (2026-11-22T03:09:16Z)
- (audit intent) `fm-reviewer (Sonnet) read the review-fix commit on the kept lane against the original findings on 2026-11-21, read-only` → approve: 3 rounds against 8 waiters; a lucky pass is about 1 in 729 [tree 0680f41e6e10] (2026-11-22T04:28:58Z)
- (audit adversary) `fm-reviewer (Sonnet) read the review-fix commit on the kept lane against the original findings on 2026-11-21, read-only` → approve [tree 0680f41e6e10] (2026-11-22T04:28:58Z)
- (audit edge) `fm-reviewer (Sonnet) read the review-fix commit on the kept lane against the original findings on 2026-11-21, read-only` → approve [tree 0680f41e6e10] (2026-11-22T04:28:58Z)
- (audit operator) `fm-reviewer (Sonnet) read the review-fix commit on the kept lane against the original findings on 2026-11-21, read-only` → approve with nits: about 2 s of sleeps in the test [tree 0680f41e6e10] (2026-11-22T04:28:58Z)
- (audit maintainer) `fm-reviewer (Sonnet) read the review-fix commit on the kept lane against the original findings on 2026-11-21, read-only` → approve [tree 0680f41e6e10] (2026-11-22T04:28:58Z)
- (ac 1) `python3 plugin/tests/run.py test_slot_priority` → exit 0 · Ran 20 tests in 12.4s (7 jobs, 16 at a time; slowest: LowYieldsToBuilders 4s, GateKeepsFirstClaim.test_a_gate_beside_many_ordinary_waiters_takes_the_freed_slot_first 4s, GateKeepsFirstClaim.test_an_ordinary_run_leaves_a_freed_slot_to_a_gate_past_the_deferral_bound 1s; cpu 8.2 s) / OK [ran] [tree 4c245a1ab818] [world c30dcdb9a4] (2026-11-22T08:02:09Z)
- (ac 2) `python3 plugin/tests/run.py test_slots test_run_lend test_run_small_slot test_run_cpu test_run_wait_wall test_run` → ✗ exit 1 · Ran 487 tests in 66.9s (184 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 26s, Stream.test_the_post_merge_verify_does_not_sit_at_zero_jobs_beside_a_stream_of_ordinary_runs 18s, Recorder 12s; cpu 363.0 s; waited 32 s of 67 s wall for a slot (48%), 200 s summed over jobs) / FAILED (1 classes: test_run.EnvClassified) [ran] [tree 4c245a1ab818] [world c30dcdb9a4] (2026-11-22T08:02:09Z)
- (step 1) `python3 plugin/tests/run.py test_slot_priority -k GateKeepsFirstClaim` → exit 0 · Ran 5 tests in 6.1s (1 jobs, 16 at a time; slowest: GateKeepsFirstClaim 5s; cpu 1.2 s) / OK [ran] [tree 4c245a1ab818] [world c30dcdb9a4] (2026-11-22T08:02:09Z)
- (ac 2) `python3 plugin/tests/run.py test_slots test_run_lend test_run_small_slot test_run_cpu test_run_wait_wall test_run` → ✗ exit 1 · Ran 282 tests in 267.6s (156 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 62s, Scenario 17s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 14s; cpu 442.4 s; waited 226 s of 268 s wall for a slot (84%), 2531 s summed over jobs); 252 more green in the cache; joined 1 (1 tests green in a run beside this one) / FAILED (1 classes: test_run.EnvClassified) [ran] [tree 7770562c3f2a] [world c30dcdb9a4] (2026-11-22T09:09:11Z)
- (ac 2) `python3 plugin/tests/run.py test_slots test_run_lend test_run_small_slot test_run_cpu test_run_wait_wall test_run` → exit 0 · Ran 350 tests in 59.2s (185 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 33s, Stream.test_the_post_merge_verify_does_not_sit_at_zero_jobs_beside_a_stream_of_ordinary_runs 15s, Stream.test_a_priority_run_keeps_more_than_half_the_pool_beside_two_streams_of_short_runs 12s; cpu 400.6 s; waited 38 s of 59 s wall for a slot (64%), 237 s summed over jobs; left free slots to others: fair share 12 s of 59 s wall); 137 more green in the cache / OK [ran] [tree e070d26515da] [world c30dcdb9a4] (2026-11-22T11:37:53Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 45c02fabb)` → as recorded before the merge, after lane tip 45c02fabb [tree e070d26515da] (2026-11-22T11:37:53Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 45c02fabb)` → as recorded before the merge, after lane tip 45c02fabb [tree e070d26515da] (2026-11-22T11:37:53Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 45c02fabb)` → as recorded before the merge, after lane tip 45c02fabb [tree e070d26515da] (2026-11-22T11:37:53Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 45c02fabb)` → as recorded before the merge, after lane tip 45c02fabb [tree e070d26515da] (2026-11-22T11:37:53Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 45c02fabb)` → as recorded before the merge, after lane tip 45c02fabb [tree e070d26515da] (2026-11-22T11:37:53Z)
## Log
- 2026-11-18T21:34:17Z created
- 2026-11-18T21:34:27Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_slot_priority`
- 2026-11-18T21:34:27Z criterion 1 text: placeholder → A priority (gate) run waiting beside many ordinary waiters takes freed ordinary slots before them for its whole wait, not only DEFER_MAX; a lane run under a deadline still gets the reserve/express slots
- 2026-11-18T21:34:27Z evidence 2026-11-18 15:20: train 4's gate (run.py, SAMPO_SLOT_PRIORITY=1) held 0 of 8 slots after 78 min, 8 prio- markers, ~30 wait- markers from builder run.py processes; 8-slot pool from sampo cpu cap 50 on 16 CPUs; DEFER_MAX=300 s ends the deferral per episode, then the gate draws about 1/N; slot holders were builder runs started 1-13 min earlier
- 2026-11-18T21:35:36Z criterion 2 verify: `placeholder` → `python3 plugin/tests/run.py test_slots test_run_lend test_run_small_slot test_run_cpu test_run_wait_wall test_run`
- 2026-11-18T21:35:40Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5050.builder.md
- 2026-11-18T21:35:56Z focused
- 2026-11-18T21:35:56Z predicted from its closes: 42 min, 1 attempt(s)
- 2026-11-18T22:26:58Z set priority=urgent
- 2026-11-18T22:26:58Z urgent: the gate's starvation holds 40+ finished lanes unlanded (UNMERGED_MAX refuses new briefs), so this drains the pile
- 2026-11-18T22:45:18Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-19T16:53:31Z check started on 11aee906e (pid 1033239, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5050.log)
- 2026-11-19T16:53:31Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T17:11:07Z repo-shape modules green on 11aee906e: the check runs the rest without the classes
- 2026-11-19T17:11:07Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-20T07:53:43Z batch check of 4 lanes was red on 11aee906e: each lane is checked alone in turn
- 2026-11-21T21:02:57Z merged worktree-wf_a182b0a6-5a8-2 in merge train
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T03:28:32Z not reverted: test_run.EnvClassified already fail on ce92c5366's first parent
- 2026-11-22T06:20:56Z folded in from a discovered capture: Train gate starves behind builder test runs: the merge train's gate (SAMPO_SLOT_PRIORITY) waited 78 min for its 8 classes while ~30 builder run.py processes took every freed slot of the 8-slot pool (sampo cpu cap 50); DEFER_MAX=300 s bound… (f-3ff3fae0) — whole text: audits/T-5050.finding-3ff3fae0.md
- 2026-11-22T08:00:12Z merged worktree-wf_a182b0a6-5a8-2 in merge train
- 2026-11-22T08:02:09Z land: close refused: T-5050 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_slots test_run_lend test_run_small_slot test_run_cpu test_run_wait_wall test_run → ✗ exit 1 · Ran 487 tests in 66.9s (184 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 26s, Stream.test_the_post_merge_verify_does_not_sit_at_zero_jobs_beside_a_stream_of_ordin… @ ec0d1ef52dd0 45c02fabb eb8fbd5683e8
- 2026-11-22T09:09:12Z land: close refused: T-5050 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_slots test_run_lend test_run_small_slot test_run_cpu test_run_wait_wall test_run → ✗ exit 1 · Ran 282 tests in 267.6s (156 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 62s, Scenario 17s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 14s; cpu … @ 4a7a99ba304f 45c02fabb ce39acb3012d
- 2026-11-22T11:38:02Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T11:38:09Z done
- 2026-11-22T11:38:09Z land: close commit pending
- 2026-11-22T11:38:18Z committed 31682fbc6 (1 file)
- 2026-11-22T11:38:19Z land: close committed
- 2026-11-22T11:38:19Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_a182b0a6-5a8-2
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-4789-review: Verdict: changes needed.** I found no deadlock or BLOCKER, but there is one MEDIUM logic regression (e), one MEDIUM test-flake risk, and three sm…
- T-4247 [PERFORMANCE M, done, 3 steps] A small test run never waits behind a gate: one or two test classes take an express slot at once — lesson: A throttle that defers t…
- T-4789 [PERFORMANCE M, done, 1 steps] PERF: fair test slots (T-4688) cut the runs that gate everything to a crawl when several… — lesson: before reporting a scheduler ch…
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
## Close fields
CHANGELOG: A waiting merge-train gate keeps first claim on freed test slots for its whole wait instead of only the first 300 s, while small and narrow lane runs still take the reserve slots beside it (T-5050).
TITLE: A waiting gate keeps first claim on freed test slots (T-5050)
LESSON: A priority rule with a time limit has to tell the waiter that needs it bounded (a short priority run) from the one that doesn't (the gate everything waits on); one limit for both starves the long one.
NUMBERS: none: the 78-min gate wait isn't reproducible in a lane; the test shows the gate takes the freed slot first in 2 of 2 rounds against 4 waiters (about 1 in 5 before the fix).
DOCS: none: the rule is in cpu_slot's docstring and the GATE_SUFFIX comment; no user-facing command changed.
WHY-NOT-CAUGHT: test_slot_priority checked deferral only with plain prio- markers and DEFER_MAX patched short, so no test held a gate waiting past the limit next to several ordinary waiters.
## Measurements
none: the 78-min gate wait isn't reproducible in a lane; the test shows the gate takes the freed slot first in 2 of 2 rounds against 4 waiters (about 1 in 5 before the fix).
## Why not caught
test_slot_priority checked deferral only with plain prio- markers and DEFER_MAX patched short, so no test held a gate waiting past the limit next to several ordinary waiters.
## Lessons
- A priority rule with a time limit has to tell the waiter that needs it bounded (a short priority run) from the one that doesn't (the gate everything waits on); one limit for both starves the long one.
## Files touched
- plugin/tests/test_slot_priority.py
- plugin/tests/run.py
- plugin/tests/test_run_lend.py
