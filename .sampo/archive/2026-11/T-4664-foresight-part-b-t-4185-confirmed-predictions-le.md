---
id: T-4664
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: [T-4662]
source: user
created: 2026-11-14T16:51:39Z
updated: 2026-11-15T10:09:19Z
inferred_deps: [T-4185]
inferred_why: T-4185: named in its request
group: Foresight parts A, B, C
builder_model: haiku
base: cf3319e7150b2b6d8c04b8ef8de6de2643bd4970
base_tree: 771026a2b0521fd11e43ba01d3daf24a0289fd5c
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-11-15T02:57:13Z
plan0_scope: []
builder_returned: 2026-11-15T04:31:48Z
lane_stop: merged 2026-11-15T10:05:00Z
verified: strong
unproven: [docs]
lane_verified: b81870f4f19fab273a78cbaf8f8827cdb5fa299f
---
# Foresight part B (T-4185): confirmed predictions lead sampo next and continue the session once
## Raw request
> Foresight part B (T-4185): confirmed predictions lead sampo next and continue the session once
## Interpretation
Reading 1 (chosen): part A (T-4662, read plugin/lib/sampo/ahead.py first: rows, is_open, may_interrupt, tick) books checked predictions and nothing reads them. This part makes the session read them: (a) the Stop hook starts ahead.tick detached, beside the steer meter's detached tick (find it with grep for steermeter in plugin/lib/sampo/hooks.py), never on the hook's latency path; (b) sampo next leads with 'Before the user has to say it: <text> -> <action>' for the top row where may_interrupt is true, and shows tell rows as one line; (c) with the drive on, the Stop hook's existing continuation continues the session once per turn with that top row, never twice for one row id and never while the project is paused or a user message is waiting; (d) a capture row becomes one task through the normal capture path with source 'ahead'; (e) acting is recorded by an appended event line so rows stay write-once. Notes from part A's audit to handle here: last_reply reads the project's newest transcript, which may be another session's, so the hook passes its own session's reply and turn id into tick; idle_lanes is true for any free slot with planned work, so it may capture or tell but must not continue a session whose user runs one session only (no lanes in use in the last day). Reading 2 (ruled out): act on unchecked rows too; the parent brief says a prediction without a probe can never interrupt. Reading 3 (ruled out): a new continuation mechanism; the drive has one and two would fight.
## Assumptions (confidence)
## Acceptance criteria
- [x] a confirmed row with a do action leads sampo next as 'Before the user has to say it', and with the drive on the Stop hook continues the session once with the top one, never twice for the same row id — verify with `python3 plugin/tests/run.py test_ahead -k act`
- [x] a dropped row, an unchecked row and a row already acted on never lead or continue; a capture row becomes one captured task and a tell row one line in sampo next — verify with `python3 plugin/tests/run.py test_ahead -k quiet`
- [x] the tick runs detached from the Stop hook, off its latency path, and the hook and foresight suites stay green — verify with `python3 plugin/tests/run.py test_hooks test_foresight`
## Non-goals
No scoring against the user's next message and no muting (part C); no paid model; no change to what may_interrupt allows; the rules file is not touched.
## Approach (options → choice → why)
1) use what exists: ahead.py's may_interrupt and rows, the drive's continuation and its once-per-turn bookkeeping in hooks.py, the steer meter's detached start, core's capture, the next verb's lead-line list. Measure: tests with a fixture project and rows written by a fake tick: the three criteria, plus: paused project does nothing; two Stop hooks in a row continue once; a row whose probe turned false since booking is re-run and not acted on; the hook's added time is under 50 ms (assert on a timed call with the tick stubbed). Likely outcome: about 150 lines over ahead.py, hooks.py and the next verb; fails if: the continuation text is ignored by the session as one more note (then the lead line must be the single required action of sampo next, replacing the default). 2) only the sampo next line, no continuation. Likely outcome: no hook risk; fails if: the parent brief calls this 'a note again'. 3) do less: wire the detached tick only and let part C measure precision first. Likely outcome: real rows to judge before anything interrupts; fails if: nothing the user sees changes. Choice 1 (80%), built so that the continuation sits behind the same precision gate part C fills in (a function that returns True for now).
## Risks and rollback
Risk: a wrong confirmed prediction continues a session once (bounded to one per turn and one per row). Rollback: revert the commit; sampo drive off also stops it.
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, docs/map/files-lib-3.md, CHANGELOG.md; past FIXes T-2610, T-2616, T-2624, T-2629, T-2667.
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_ahead.py; ahead.act(p) marks rows acted through a new row state (rows stay append-only: an 'acted' event line, read by rows()); sampo next's lead line; the drive continuation in the Stop hook; the detached tick next to the steer meter's; map note and MASTER.md line
## Resume here
<!-- auto -->
- 2026-11-15T04:13:12Z steps 1/1 done
- git: worktree-agent-a7347649b93b40351; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_ahead.py, .fm-scratch/d1.json, docs/map/files-lib-1.md, .fm-scratch/a2.json
## Docs impact
docs/map/files-lib-1.md (the fmahead bullet names the part B functions)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_ahead -k act 2>&1 | tail -15` → ✗ exit 1 · Ran 25 tests in 13.6s (6 jobs, 8 at a time; slowest: ActHook 2s, Act 2s, Show 1s; cpu 5.3 s) / FAILED (3 classes: test_ahead.Act, test_ahead.ActHook, test_ahead.Quiet) [ran] [tree 21c5e7c1906d] [world c30dcdb9a4] (2026-11-15T03:04:01Z)
- (step 1) `python3 plugin/tests/run.py test_ahead -k act` → ✗ exit 1 · Ran 25 tests in 8.9s (6 jobs, 8 at a time; slowest: ActHook 2s, Act 2s, Show 1s; cpu 2.9 s) / FAILED (3 classes: test_ahead.Act, test_ahead.ActHook, test_ahead.Quiet) [ran] [tree 21c5e7c1906d] [world c30dcdb9a4] (2026-11-15T03:04:14Z)
- (ac 1) `python3 plugin/tests/run.py test_ahead -k act` → ✗ exit 1 · Ran 25 tests in 6.3s (6 jobs, 8 at a time; slowest: ActHook 2s, Act 1s, Tick 0s; cpu 3.7 s) / FAILED (2 classes: test_ahead.Act, test_ahead.Show) [ran] [tree f7de1adc8431] [world c30dcdb9a4] (2026-11-15T03:06:41Z)
- (step 1) `python3 plugin/tests/run.py test_ahead -k act` → exit 0 · Ran 25 tests in 5.4s (6 jobs, 8 at a time; slowest: ActHook 2s, Act 2s, Tick 1s; cpu 3.6 s) / OK [ran] [tree e030063a19be] [world c30dcdb9a4] (2026-11-15T03:22:37Z)
- (step 1) `python3 plugin/tests/run.py test_ahead -k quiet` → exit 0 · Ran 17 tests in 4.7s (3 jobs, 8 at a time; slowest: ActHook 2s, Quiet 1s, Show 0s; cpu 3.1 s) / OK [ran] [tree e030063a19be] [world c30dcdb9a4] (2026-11-15T03:22:44Z)
- (step 1) `python3 plugin/tests/run.py test_hooks test_foresight` → exit 0 · Ran 359 tests in 378.2s (132 jobs, 8 at a time; slowest: Stop 45s, PreToolUse 23s, SessionStart 20s; cpu 165.2 s; waited 325 s of 378 s wall for a slot (86%), 2393 s summed over jobs) / OK [ran] [tree e030063a19be] [world c30dcdb9a4] (2026-11-15T03:29:06Z)
- (step 1) `python3 plugin/tests/run.py test_ahead -k act` → exit 0 · Ran 26 tests in 8.5s (11 jobs, 8 at a time; slowest: Act 1s, ActHook.test_act_the_tick_is_started_beside_the_steer_meters_with_this_sessions_reply 1s, ActHook.test_quiet_a_dropped_an_unchecked_and_an_acted_row_never_continue 1s; cpu 4.4 s) / OK [ran] [tree f65048a64dbb] [world c30dcdb9a4] (2026-11-15T03:30:34Z)
- (step 1) `python3 plugin/tests/run.py test_ahead -k quiet` → exit 0 · Ran 17 tests in 5.9s (9 jobs, 8 at a time; slowest: Quiet 1s, ActHook.test_quiet_a_dropped_an_unchecked_and_an_acted_row_never_continue 1s, ActHook.test_quiet_a_transcript_that_cannot_say_fails_closed 1s; cpu 3.9 s) / OK [ran] [tree f65048a64dbb] [world c30dcdb9a4] (2026-11-15T03:30:41Z)
- (step 1) `python3 plugin/tests/run.py test_hooks test_foresight` → exit 0 · Ran 327 tests in 1153.1s (257 jobs, 8 at a time; slowest: NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 8s, NoTaskGateQueue.test_a_marathon_run_is_sent_to_find_more_work_after_the_asked_work 6s, SessionStart.test_budget_holds_with_large_queue 5s; cpu 177.7 s; waited 1142 s of 1153 s wall for a slot (99%), 7712 s summed over jobs); 32 more green in the cache / OK [ran] [tree f65048a64dbb] [world c30dcdb9a4] (2026-11-15T03:49:57Z)
- (step 1) `python3 plugin/tests/run.py test_ahead` → exit 0 · Ran 12 tests in 11.1s (2 jobs, 8 at a time; slowest: Quiet 2s, AheadCommand 1s; cpu 7.5 s); 76 more green in the cache / OK [ran] [tree 876ccc7439e5] [world c30dcdb9a4] (2026-11-15T04:06:20Z)
- (step 1) `python3 plugin/tests/run.py test_hooks test_foresight test_tidy` → exit 0 · Ran 362 tests in 281.5s (188 jobs, 8 at a time; slowest: Stop 58s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 8s, StalePlans.test_an_untracked_scope_file_newer_than_the_plan_flags_a_replan_until_a_log_line_says_it_was_reread 8s; cpu 190.1 s; waited 268 s of 281 s wall for a slot (95%), 1253 s summed over jobs); 56 more green in the cache / OK [ran] [tree 2ebe10b2418a] [world c30dcdb9a4] (2026-11-15T04:11:05Z)
- (step 1) `python3 plugin/tests/run.py test_ahead -k act` → exit 0 · Ran 27 tests in 4.4s (7 jobs, 8 at a time; slowest: ActHook 2s, Act 1s, Quiet 1s; cpu 3.5 s) / OK [ran] [tree 2ebe10b2418a] [world c30dcdb9a4] (2026-11-15T04:11:57Z)
- (step 2) `python3 plugin/tests/run.py test_ahead -k quiet` → exit 0 · Ran 19 tests in 4.7s (3 jobs, 8 at a time; slowest: ActHook 3s, Quiet 1s, Show 0s; cpu 3.2 s) / OK [ran] [tree 2ebe10b2418a] [world c30dcdb9a4] (2026-11-15T04:12:03Z)
- (step 1) `python3 plugin/tests/run.py test_ahead -k safe` → ✗ exit 1 · Ran 12 tests in 4.0s (1 jobs, 8 at a time; slowest: Safe 1s; cpu 1.4 s) / FAILED (1 classes: test_ahead.Safe) [ran] [tree 5997da6c1403] [world c30dcdb9a4] (2026-11-15T04:14:20Z)
- (step 1) `python3 plugin/tests/run.py test_ahead -k safe` → ✗ exit 1 · Ran 12 tests in 4.3s (1 jobs, 8 at a time; slowest: Safe 1s; cpu 1.4 s) / FAILED (1 classes: test_ahead.Safe) [ran] [tree a25de3c4882f] [world c30dcdb9a4] (2026-11-15T04:14:28Z)
- (step 1) `python3 plugin/tests/run.py test_ahead -k safe` → exit 0 · Ran 12 tests in 2.8s (1 jobs, 8 at a time; slowest: Safe 1s; cpu 1.4 s) / OK [ran] [tree 4c08bec4e40c] [world c30dcdb9a4] (2026-11-15T04:14:36Z)
- (step 1) `python3 plugin/tests/run.py test_ahead` → exit 0 · Ran 91 tests in 22.1s (9 jobs, 8 at a time; slowest: ActHook 8s, AheadCommand 3s, Show 3s; cpu 16.6 s; waited 10 s of 22 s wall for a slot (44%), 36 s summed over jobs) / OK [ran] [tree 4c08bec4e40c] [world c30dcdb9a4] (2026-11-15T04:15:05Z)
- (step 1) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → exit 0 · Ran 305 tests in 944.6s (160 jobs, 8 at a time; slowest: PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 36s, Fences.test_a_panel_that_quits_or_hangs_never_passes 29s, RenameScan.test_no_fm_only_command_regex 11s; cpu 182.9 s; waited 924 s of 945 s wall for a slot (98%), 7053 s summed over jobs); 190 more green in the cache; joined 1 (1 tests green in a run beside this one) / OK [ran] [tree 4c08bec4e40c] [world c30dcdb9a4] (2026-11-15T04:30:57Z)
- (step 1) `python3 plugin/tests/run.py test_hooks test_foresight` → exit 0 · Ran 322 tests in 984.9s (169 jobs, 8 at a time; slowest: Stop 43s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 9s, NoTaskGateKinds 8s; cpu 170.8 s; waited 933 s of 985 s wall for a slot (95%), 7196 s summed over jobs); 54 more green in the cache / OK [ran] [tree 4c08bec4e40c] [world c30dcdb9a4] (2026-11-15T04:31:36Z)
- (audit self) `read check_do, SAFE_VERBS and rows() in the lane after rounds 2 and 3; checked each allowlisted verb's real usage line for state-changing positional words` → found cpu cap/goal and inbox pick/prefer through free positional words in round 2; round 3 gives each verb its own argument rule (no word after next, state, queue, inbox, gates, cpu, doctor, digest; a path for find and outline; plain words for which) and drops status, ci-watch, recall; nothing has run in a live session [tree a481cde19b1d] (2026-11-15T04:33:36Z)
- (audit intent) `the builder's criteria and tests against the task's ask (a confirmed prediction leads sampo next and continues once)` → met in tests: lead line, one continuation per row and per turn, capture rows to tasks (confirmed only, cap 5), tell rows a line; the tick runs detached; part C's precision gate is a stub that always passes [tree a481cde19b1d] (2026-11-15T04:33:37Z)
- (audit adversary) `independent reviewer pass on round 1 (verdict: do not merge), then my own read of rounds 2 and 3` → fixed: the action is an explicit read-only table checked at booking and at every read (a hand-written hostile row neither leads nor continues, booked dropped); no flags, quotes or shell characters; the prediction is shown as quoted model text, not an instruction; only confirmed captures become tasks, labelled unverified; the saved reply is 0600 and redacted; a reply that asks the user is never continued; loop bounded by stop_hook_active and once per turn. Open: an act append during a trim can be lost (a row acted once more); the table must be kept by hand when a verb gains a state-changing word [tree a481cde19b1d] (2026-11-15T04:33:37Z)
- (ac 1) `python3 plugin/tests/run.py test_ahead -k act` → exit 0 · Ran 28 tests in 2.2s (7 jobs, 8 at a time; slowest: ActHook 1s, Act 1s, Show 0s; cpu 3.3 s) / OK [ran] [tree c26a9892bd3d] [world c30dcdb9a4] (2026-11-15T10:07:20Z)
- (ac 2) `python3 plugin/tests/run.py test_ahead -k quiet` → exit 0 · Ran 19 tests in 3.0s (3 jobs, 8 at a time; slowest: ActHook 2s, Quiet 1s, Show 0s; cpu 2.9 s) / OK [ran] [tree c26a9892bd3d] [world c30dcdb9a4] (2026-11-15T10:07:20Z)
- (ac 3) `python3 plugin/tests/run.py test_hooks test_foresight` → exit 0 · Ran 208 tests in 120.9s (105 jobs, 8 at a time; slowest: Stop 66s, PredictionBook.test_predictions_report_hit_rates_beside_the_baseline_and_mute_a_kind_that_trails_it 10s, SessionStart.test_budget_holds_with_large_queue 10s; cpu 114.6 s; waited 41 s of 121 s wall for a slot (34%), 171 s summed over jobs); 196 more green in the cache / OK [ran] [tree c26a9892bd3d] [world c30dcdb9a4] (2026-11-15T10:07:20Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9040de5ad)` → as recorded before the merge, after lane tip 9040de5ad [tree c26a9892bd3d] (2026-11-15T10:07:20Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9040de5ad)` → as recorded before the merge, after lane tip 9040de5ad [tree c26a9892bd3d] (2026-11-15T10:07:20Z)
## Log
- 2026-11-14T16:51:39Z created
- 2026-11-14T16:51:42Z set depends_on=['T-4662']
- 2026-11-15T02:56:54Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4664.builder.md
- 2026-11-15T02:57:13Z focused
- 2026-11-15T02:57:13Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-11-15T03:58:17Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-15T04:12:20Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-15T04:31:48Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-15T07:55:38Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 273 affected test module(s), failing test_train_machine_first.MachineLine; blamed: bisection, 2 probe(s) of only test_train_machine_first.MachineLine
    AssertionError: "FAIL[105 chars]fills; Sampo could free: 35 old outputs 2.3 MB[73 chars]ode)" != "FAIL[105 chars]fills"
    - FAIL  disk                 2 GB free (0%) on the disk holding Sampo's state: hooks and builders fail when it fills; Sampo could free: 35 old outputs 2.3 MB (sampo tidy --apply removes the finished lanes and the idle lanes' bytecode)
    + FAIL  disk                 2 GB free (0%) on the disk holding Sampo's state: hooks and builders fail when it fills
     : the pinned example is doctor's own rendering
    
    ----------------------------------------------------------------------
    Ran 3 tests in 0.006s
    
    FAILED (failures=1)
    
      failed class: test_train_machine_first.MachineLine
    
    Ran 5057 tests in 1653.1s (3277 jobs, 8 at a time; slowest: Rendered 94s, LeanKindGateHookDelay 52s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 36s; cpu 4201.0 s; waited 1617 s of 1653 s wall for a slot (98%), 5841 s summed over jobs); 2588 more green in the cache
    
    FAILED (1 classes: test_train_machine_first.MachineLine)
- 2026-11-15T10:05:00Z merged worktree-agent-a7347649b93b40351 in merge train
- 2026-11-15T10:07:43Z done
- 2026-11-15T10:07:51Z committed 47b2989d9 (1 file)
- 2026-11-15T10:07:57Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a7347649b93b40351
- 2026-11-15T10:09:19Z verified: the full suite is green on 7d0e6b68a, which contains b81870f4f
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4185 [FEATURE L, planned, 4 steps] STEER 2026-11-10 (verbatim): 'and its not just those things either, i want the AI to…
- T-4662 [FEATURE M, done, 1 steps] Foresight part A (T-4185): sampo ahead writes checked predictions of the user's next steer as rows — lesson: A foresight feature is onl…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- similar finished tasks took 1–4 steps
## Close fields
CHANGELOG: A probe-confirmed foresight prediction now leads `sampo next` as "Before the user has to say it" and, with the drive on, continues the session once per row, while capture rows become inbox tasks and tell rows a line in `sampo next` (T-4664).
TITLE: Foresight part B: act on booked predictions in sampo next and the Stop hook (T-4664)
LESSON: A feature that acts on stored model output must act only through fields checked at write time, once per row and once per turn, and keep its work off the hook's latency path.
NUMBERS: Stop hook cpu p50: 106 ms → 110 ms (bench_hooks.py, 30 runs, loaded machine; wall p50 171 → 141 ms is load noise)
DOCS: docs/map/files-lib-1.md (the fmahead bullet names the part B functions)
WHY-NOT-CAUGHT: none: new feature, not a fix
## Measurements
Stop hook cpu p50: 106 ms → 110 ms (bench_hooks.py, 30 runs, loaded machine; wall p50 171 → 141 ms is load noise)
## Why not caught
none: new feature, not a fix
## Lessons
- A feature that acts on stored model output must act only through fields checked at write time, once per row and once per turn, and keep its work off the hook's latency path.
## Plan gaps
- failed first: step 1 failing tests in plugin/tests/test_ahead.py; ahead.act(p) marks rows acted through a new row state …
## Files touched
- plugin/lib/sampo/ahead.py
- plugin/tests/test_ahead.py
- .fm-scratch/ahead_tick.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/core.py
- docs/map/files-lib-1.md
- .fm-scratch/t1.json
- .fm-scratch/t2.json
- .fm-scratch/a1.json
- plugin/lib/sampo/tidy.py
- plugin/tests/test_zztmp.py
- .fm-scratch/d1.json
- .fm-scratch/a2.json
