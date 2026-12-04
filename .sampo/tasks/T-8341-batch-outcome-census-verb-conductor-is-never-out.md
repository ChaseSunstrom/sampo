---
id: T-8341
type: FEATURE
tier: M
status: blocked
priority: normal
scope: [plugin/lib/sampo/outcomes.py, plugin/lib/sampo/night.py, plugin/tests/test_outcomes.py, plugin/tests/test_census_night.py, plugin/tests/test_outcome_census.py, plugin/lib/sampo/foldpage.py, plugin/lib/sampo/cli.py, plugin/tests/test_lanepilot_trigger.py, plugin/lib/sampo/liveline.py, docs/map/files-lib-4.md, docs/map/files-lib-7.md]
depends_on: [T-6713]
source: discovered
created: 2026-11-29T23:26:19Z
updated: 2026-12-01T15:51:43Z
asked: derived
batch: [T-6900, T-6901, T-6904, T-6908, T-7248, T-7621, T-7622, T-7623]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_watchdog -k ownerless, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*']
base_note: Calibration: this plan states Choice 45% where FEATURE M closes (945) held on the first finish 96% of the time: 51 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
rival_at: 2026-12-01T05:41:13Z
rival_split: true
base: 0f2da6dde19a8fd50ec592baa4234d02869db7f5
base_tree: afcda57d42c599e5b6f6d4a92138cb55d3c5deaf
predict_minutes: 46
predict_attempts: 1
plan0_at: 2026-12-01T06:58:29Z
plan0_scope: [plugin/lib/sampo/outcomes.py, plugin/lib/sampo/night.py, plugin/tests/test_outcomes.py, plugin/tests/test_census_night.py, plugin/tests/test_outcome_census.py]
builder_model: sonnet
review_tree: 9fb2035e08c1
ptier: normal
ptier_why: claimed M; 5 files; 156 changed lines; no linked test for plugin/lib/sampo/foldpage.py, plugin/lib/sampo/outcomes.py, plugin/lib/sampo/selfaware.py
verified: strong
lane_passed: {"tree": "9fb2035e08c1c43f2489a0b908d75ab64b6769dd", "cmds": ["python3 plugin/tests/run.py test_outcome_census -k T6900", "python3 plugin/tests/run.py test_outcome_census -k T6901", "python3 plugin/tests/run.py test_outcome_census -k T6904", "python3 plugin/tests/run.py test_outcome_census -k T6908", "python3 plugin/tests/run.py test_outcome_census -k T7248", "python3 plugin/tests/run.py test_outcome_census -k T7621", "python3 plugin/tests/run.py test_outcome_census -k T7622", "python3 plugin/tests/run.py test_outcome_census -k T7623"]}
deferred_to: T-9315
deferred_tree: 2c8a6af4094f
pilot_outcome: accepted
pilot_reason: 
lane_stop_tip: 4f6baeb23fc9cfb0b56c531024d8b1e5bd270e00
recoveries: [run_unfinished@2026-12-01T09:30:42Z, run_unfinished@2026-12-01T11:01:51Z, run_unfinished@2026-12-01T11:23:52Z]
unproven: [docs]
changes_asked: ab8e6c36277da8b17
changes_asked_tree: 9fb2035e08c1
resume_why: the land parked the lane: red_after_merge
parked_tip: 4f6baeb23fc9cfb0b56c531024d8b1e5bd270e00
parked_for: T-9546
---
# Batch: Outcome census: verb conductor is never…; Outcome census: verb misses is used, ne…; Outcome census: night census…
## Raw request
> T-6900: Outcome census: verb conductor is never used in 14 days: wire it in (who should reach it, when) or retire it (remote was registered but the session relayed by tmux)
> T-6901: Outcome census: verb misses is used, never effective in 14 days: wire it in (who should reach it, when) or retire it (caught 2 of 7 asks)
> T-6904: Outcome census: night census is never used in 14 days: wire it in (who should reach it, when) or retire it
> T-6908: Outcome census: verb foldcheck.cmd_check is no caller on the default path: wire it in (who should reach it, when) or retire it
> T-7248: Outcome census: night pre-plan T-5704 is never used in 14 days: wire it in (who should reach it, when) or retire it
> T-7621: Outcome census: night no-lead drill is never used in 14 days: wire it in (who should reach it, when) or retire it
> T-7622: Outcome census: night pre-plan T-5934 is never used in 14 days: wire it in (who should reach it, when) or retire it
> T-7623: Outcome census: night repeats is never used in 14 days: wire it in (who should reach it, when) or retire it
## Interpretation
Reading 1 (chosen): eight census items (T-6900, T-6901, T-6904, T-6908, T-7248, T-7621, T-7622, T-7623) each name a verb or night job the 14-day census reads as never used. Each member gets its own wire-or-retire decision, made from a grep of its symbol on the default path, all in one batch with one gate run. Reading 2 (ruled out): retire all eight in one sweep of the dispatch tables in plugin/lib/sampo/cli.py and plugin/lib/fmcli.py. It is ruled out because each ticket asks for wire-in first ('who should reach it, when'), and a verb with a default-path caller can be counted as reached by a table entry at plugin/lib/sampo/outcomes.py:1620 (REACHED), so deleting it is the second choice, not the first.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6900: verb conductor is wired to a named default-path caller or retired — verify with `python3 plugin/tests/run.py test_outcome_census -k T6900`
- [x] T-6901: verb misses is wired to a named default-path caller or retired — verify with `python3 plugin/tests/run.py test_outcome_census -k T6901`
- [x] T-6904: night census is wired to a named default-path caller or retired — verify with `python3 plugin/tests/run.py test_outcome_census -k T6904`
- [x] T-6908: verb foldcheck.cmd_check is wired to a named default-path caller or retired — verify with `python3 plugin/tests/run.py test_outcome_census -k T6908`
- [x] T-7248: night pre-plan T-5704 is wired to a named default-path caller or retired — verify with `python3 plugin/tests/run.py test_outcome_census -k T7248`
- [x] T-7621: night no-lead drill is wired to a named default-path caller or retired — verify with `python3 plugin/tests/run.py test_outcome_census -k T7621`
- [x] T-7622: night pre-plan T-5934 is wired to a named default-path caller or retired — verify with `python3 plugin/tests/run.py test_outcome_census -k T7622`
- [x] T-7623: night repeats is wired to a named default-path caller or retired — verify with `python3 plugin/tests/run.py test_outcome_census -k T7623`
## Non-goals
## Approach (options → choice → why)
Option 1: use what exists: add each wired member as an entry in outcomes.py REACHED (line 1620), following the BOOK_REACHED (line 1647) and SKILL_REACHED (line 1655) pattern; add night jobs to night.py NAMES (line 33) and the jobs() loop (line 104) with their emitter; retire the members with no caller from cli.py or fmcli.py; fails if: a wired entry names a caller reached only from a test or from .sampo/tasks files, so the census still reads it as unused; likely outcome: some members are wired and the rest retired, with no new behaviour on the default path. Option 2: each member alone: one plan read and one gate run per member; fails if: all members touch the same REACHED dict and NAMES tuple, so single-member lanes conflict on merge; likely outcome: eight plan reads and eight gate runs for the same result. Option 3: do less: retire only the members a grep finds with no caller on any default path, and leave every other member open with its wire-in question; fails if: the open members keep the same unused reading and the batch closes without a decision on them; likely outcome: a second plan for the open members. Choice 1 (60%): option 1 is the only route that gives each member the wire-or-retire decision its ticket asks for, and the per-member grep on the default path settles each one. The test module plugin/tests/test_outcome_census.py is new, so its first red test creates it.
## Risks and rollback
A wired caller on plugin/lib/sampo/hooks.py changes behaviour for every session, so any such entry also runs plugin/tests/bench_hooks.py --runs 20 and plugin/tests/e2e/roundtrip.py before close. A verb that dynamic dispatch in cli.py or fmcli.py still names fails at runtime after a delete, so each retire greps the dispatch tables and runs its own -k line. A census zero is a false zero when the usage log is rotated: check the log's date range before each retire. T-6908 retires test_accept_check.py coverage only after its scope is widened in the plan. Undo: revert the batch commit; the REACHED entries and the new test module are additive, and retired verbs return from git history.
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanepilot_trigger.py, CHANGELOG.md, plugin/lib/sampo/cli.py, plugin/tests/test_gate_ledger.py, plugin/tests/test_night.py.
## Execution prompt
## Steps
1. [x] Red first: create plugin/tests/test_outcome_census.py with one red test per member (T6900, T6901, T6904, T6908, T7248, T7621, T7622, T7623), each asserting that the member is reached by a default path (REACHED at outcomes.py:1620, NAMES at night.py:33, jobs() at night.py:104) or is absent from the dispatch tables; run each with its -k and confirm it fails.
2. [x] Per member, in ticket order: grep its symbol across plugin/lib/sampo, plugin/hooks and plugin/agents and classify it as dead, test-only or reachable; wire it through REACHED or NAMES and jobs() when a default path names a caller, otherwise retire it from cli.py or fmcli.py; green for its own -k line before the next member.
3. [x] After all eight: run plugin/tests/test_outcomes.py and plugin/tests/test_census_night.py for regressions; the full gates, the hook bench for any hooks.py caller, and the review run once at close.
## Resume here
<!-- auto -->
- 2026-12-01T11:27:12Z steps 3/3 done
- git: foreman/T-8341; 0 uncommitted
- touched since last checkpoint: docs/map/files-lib-4.md, docs/map/files-lib-7.md
## Docs impact
docs/map/files-lib-7.md: fmliveline bullet (moved off files-lib-4, which T-6823 leases)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_outcome_census` → ✗ exit 1 · Ran 8 tests in 25.6s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 10s; cpu 11.9 s) / FAILED (1 classes: test_outcome_census.OutcomeCensusBatch) [ran] [tree d825d99b2bcc] [world c30dcdb9a4] (2026-12-01T07:02:58Z)
- (step 2) `python3 plugin/tests/run.py test_outcome_census` → exit 0 · Ran 0 tests in 3.3s (0 jobs, 14 at a time; slowest: ; cpu 2.4 s); 8 more green in the cache / OK [ran] [tree 7225cf859fba] [world c30dcdb9a4] (2026-12-01T07:19:43Z)
- (step 3) `python3 plugin/tests/run.py test_outcome_census && python3 plugin/tests/run.py test_outcomes && python3 plugin/tests/run.py test_census_night && python3 plugin/tests/run.py test_fold_check && python3 plugin/tests/run.py test_fold_page && python3 plugin/tests/run.py test_misses_catches && python3 plugin/tests/run.py test_self_aware && python3 plugin/tests/run.py test_misses_why && python3 plugin/tests/run.py test_lanepilot_trigger && python3 plugin/tests/run.py test_cost && python3 plugin/tests/run.py test_watchdog` → exit 0 · Ran 0 tests in 15.1s (0 jobs, 14 at a time; slowest: ; cpu 12.7 s); 79 more green in the cache / OK [ran] [tree 7225cf859fba] [world c30dcdb9a4] (2026-12-01T07:25:29Z)
- (step 2) `python3 plugin/tests/run.py test_outcome_census` → exit 0 · Ran 0 tests in 2.9s (0 jobs, 14 at a time; slowest: ; cpu 2.4 s); 9 more green in the cache / OK [ran] [tree 54094fc6f234] [world c30dcdb9a4] (2026-12-01T07:31:00Z)
- (step 3) `python3 plugin/tests/run.py test_outcomes && python3 plugin/tests/run.py test_census_night && python3 plugin/tests/run.py test_fold_check && python3 plugin/tests/run.py test_fold_page && python3 plugin/tests/run.py test_misses_catches && python3 plugin/tests/run.py test_self_aware && python3 plugin/tests/run.py test_misses_why && python3 plugin/tests/run.py test_lanepilot_trigger && python3 plugin/tests/run.py test_cost && python3 plugin/tests/run.py test_watchdog` → exit 0 · Ran 0 tests in 13.3s (0 jobs, 14 at a time; slowest: ; cpu 12.0 s); 79 more green in the cache / OK [ran] [tree 54094fc6f234] [world c30dcdb9a4] (2026-12-01T07:36:14Z)
- (ac 1) `python3 plugin/tests/run.py test_outcome_census -k T6900` → exit 0 · Ran 1 tests in 15.4s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 14s; cpu 13.2 s) / OK [ran] [tree 54094fc6f234] [world c30dcdb9a4] (2026-12-01T07:38:51Z)
- (ac 2) `python3 plugin/tests/run.py test_outcome_census -k T6901` → exit 0 · Ran 1 tests in 16.7s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 15s; cpu 13.4 s) / OK [ran] [tree 54094fc6f234] [world c30dcdb9a4] (2026-12-01T07:38:51Z)
- (ac 3) `python3 plugin/tests/run.py test_outcome_census -k T6904` → exit 0 · Ran 1 tests in 18.3s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 16s; cpu 12.5 s) / OK [ran] [tree 54094fc6f234] [world c30dcdb9a4] (2026-12-01T07:38:51Z)
- (ac 4) `python3 plugin/tests/run.py test_outcome_census -k T6908` → exit 0 · Ran 1 tests in 16.6s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 15s; cpu 12.4 s) / OK [ran] [tree 54094fc6f234] [world c30dcdb9a4] (2026-12-01T07:38:51Z)
- (ac 5) `python3 plugin/tests/run.py test_outcome_census -k T7248` → exit 0 · Ran 1 tests in 15.6s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 14s; cpu 12.2 s) / OK [ran] [tree 54094fc6f234] [world c30dcdb9a4] (2026-12-01T07:38:51Z)
- (ac 6) `python3 plugin/tests/run.py test_outcome_census -k T7621` → exit 0 · Ran 1 tests in 14.1s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 13s; cpu 11.6 s) / OK [ran] [tree 54094fc6f234] [world c30dcdb9a4] (2026-12-01T07:38:51Z)
- (ac 7) `python3 plugin/tests/run.py test_outcome_census -k T7622` → exit 0 · Ran 1 tests in 14.7s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 13s; cpu 11.9 s) / OK [ran] [tree 54094fc6f234] [world c30dcdb9a4] (2026-12-01T07:38:51Z)
- (ac 8) `python3 plugin/tests/run.py test_outcome_census -k T7623` → exit 0 · Ran 1 tests in 10.6s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 9s; cpu 9.5 s) / OK [ran] [tree 54094fc6f234] [world c30dcdb9a4] (2026-12-01T07:38:51Z)
- `python3 plugin/tests/run.py test_outcome_census` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T07:31:00Z [ran] [tree 54094fc6f234] [world c30dcdb9a4] (2026-12-01T07:38:51Z)
- (audit intent) `intent and edge review (fm-reviewer pass, 5 findings, all fixed)` → fixed; all eight members wired to a named default path, verified by the census tests [tree 54094fc6f234] (2026-12-01T07:38:51Z)
- (audit edge) `intent and edge review (fm-reviewer pass, 5 findings, all fixed)` → fixed; live count guarded and project-scoped, fold check message restored, night reach keeps the flag [tree 54094fc6f234] (2026-12-01T07:38:51Z)
- (ac 1) `python3 plugin/tests/run.py test_outcome_census -k T6900` → exit 0 · Ran 1 tests in 14.9s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 13s; cpu 12.1 s) / OK [ran] [tree 05ee6022bab324ae03784de73e38108238da8109] [world c30dcdb9a4] (2026-12-01T07:50:24Z)
- (ac 2) `python3 plugin/tests/run.py test_outcome_census -k T6901` → exit 0 · Ran 1 tests in 14.1s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 12s; cpu 12.1 s) / OK [ran] [tree 05ee6022bab324ae03784de73e38108238da8109] [world c30dcdb9a4] (2026-12-01T07:50:24Z)
- (ac 3) `python3 plugin/tests/run.py test_outcome_census -k T6904` → exit 0 · Ran 1 tests in 11.3s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 10s; cpu 10.4 s) / OK [ran] [tree 05ee6022bab324ae03784de73e38108238da8109] [world c30dcdb9a4] (2026-12-01T07:50:24Z)
- (ac 4) `python3 plugin/tests/run.py test_outcome_census -k T6908` → exit 0 · Ran 1 tests in 10.8s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 10s; cpu 10.1 s) / OK [ran] [tree 05ee6022bab324ae03784de73e38108238da8109] [world c30dcdb9a4] (2026-12-01T07:50:24Z)
- (ac 5) `python3 plugin/tests/run.py test_outcome_census -k T7248` → exit 0 · Ran 1 tests in 10.0s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 9s; cpu 9.5 s) / OK [ran] [tree 05ee6022bab324ae03784de73e38108238da8109] [world c30dcdb9a4] (2026-12-01T07:50:24Z)
- (ac 6) `python3 plugin/tests/run.py test_outcome_census -k T7621` → exit 0 · Ran 1 tests in 14.0s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 13s; cpu 11.7 s) / OK [ran] [tree 05ee6022bab324ae03784de73e38108238da8109] [world c30dcdb9a4] (2026-12-01T07:50:24Z)
- (ac 7) `python3 plugin/tests/run.py test_outcome_census -k T7622` → exit 0 · Ran 1 tests in 13.7s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 12s; cpu 11.8 s) / OK [ran] [tree 05ee6022bab324ae03784de73e38108238da8109] [world c30dcdb9a4] (2026-12-01T07:50:24Z)
- (ac 8) `python3 plugin/tests/run.py test_outcome_census -k T7623` → exit 0 · Ran 1 tests in 12.3s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 11s; cpu 11.2 s) / OK [ran] [tree 05ee6022bab324ae03784de73e38108238da8109] [world c30dcdb9a4] (2026-12-01T07:50:24Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 05ee6022bab3] (2026-12-01T07:52:19Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 05ee6022bab3] (2026-12-01T07:52:19Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 2c8a6af4094f] (2026-12-01T07:54:47Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2c8a6af4094f] (2026-12-01T07:54:47Z)
- (audit intent) `fm audit run (findings deferred to T-9315)` → ok [tree 2c8a6af4094f] (2026-12-01T07:54:48Z)
- (step 1) `python3 plugin/tests/run.py test_outcome_census` → ✗ exit 1 · Ran 9 tests in 37.6s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 13s; cpu 19.1 s) / FAILED (1 classes: test_outcome_census.OutcomeCensusBatch) (start tree + this task's tests) [ran] [tree c24dcfb95513] [world c30dcdb9a4] (2026-12-01T09:36:59Z)
- (step 1) `python3 plugin/tests/run.py test_outcome_census` → exit 0 · Ran 0 tests in 3.5s (0 jobs, 14 at a time; slowest: ; cpu 2.5 s); 9 more green in the cache / OK [ran] [tree c24dcfb95513] [world c30dcdb9a4] (2026-12-01T09:36:59Z)
- (ac 1) `python3 plugin/tests/run.py test_outcome_census -k T6900` → exit 0 · Ran 1 tests in 14.1s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 13s; cpu 11.9 s) / OK [ran] [tree c24dcfb95513] [world c30dcdb9a4] (2026-12-01T09:37:19Z)
- (ac 2) `python3 plugin/tests/run.py test_outcome_census -k T6901` → exit 0 · Ran 1 tests in 10.6s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 9s; cpu 10.1 s) / OK [ran] [tree c24dcfb95513] [world c30dcdb9a4] (2026-12-01T09:37:30Z)
- (ac 3) `python3 plugin/tests/run.py test_outcome_census -k T6904` → exit 0 · Ran 1 tests in 10.9s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 10s; cpu 10.4 s) / OK [ran] [tree c24dcfb95513] [world c30dcdb9a4] (2026-12-01T09:37:42Z)
- (ac 4) `python3 plugin/tests/run.py test_outcome_census -k T6908` → exit 0 · Ran 1 tests in 10.9s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 10s; cpu 10.4 s) / OK [ran] [tree c24dcfb95513] [world c30dcdb9a4] (2026-12-01T09:37:54Z)
- (ac 5) `python3 plugin/tests/run.py test_outcome_census -k T7248` → exit 0 · Ran 1 tests in 12.5s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 11s; cpu 11.3 s) / OK [ran] [tree c24dcfb95513] [world c30dcdb9a4] (2026-12-01T09:38:10Z)
- (ac 6) `python3 plugin/tests/run.py test_outcome_census -k T7621` → exit 0 · Ran 1 tests in 13.1s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 12s; cpu 11.7 s) / OK [ran] [tree c24dcfb95513] [world c30dcdb9a4] (2026-12-01T09:38:24Z)
- (ac 7) `python3 plugin/tests/run.py test_outcome_census -k T7622` → exit 0 · Ran 1 tests in 11.9s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 11s; cpu 11.1 s) / OK [ran] [tree c24dcfb95513] [world c30dcdb9a4] (2026-12-01T09:38:37Z)
- (ac 8) `python3 plugin/tests/run.py test_outcome_census -k T7623` → exit 0 · Ran 1 tests in 11.8s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 11s; cpu 11.1 s) / OK [ran] [tree c24dcfb95513] [world c30dcdb9a4] (2026-12-01T09:38:50Z)
- (step 2) `python3 plugin/tests/run.py test_outcome_census` → exit 0 · Ran 0 tests in 2.8s (0 jobs, 14 at a time; slowest: ; cpu 2.3 s); 9 more green in the cache / OK [ran] [tree c24dcfb95513] [world c30dcdb9a4] (2026-12-01T09:38:53Z)
- (step 3) `python3 plugin/tests/run.py test_outcomes test_census_night` → exit 0 · Ran 68 tests in 77.5s (62 jobs, 14 at a time; slowest: Survival.test_settling_logs_one_grade_per_task_and_shows_in_digest_and_history 14s, TrackRecord.test_track_record_and_would_do_differently_in_digest_and_focus 13s, ModelRouter.test_a_cheaper_model_that_keeps_needing_rework_escalates_to_opus 11s; cpu 122.6 s; waited 40 s of 77 s wall for a slot (52%), 389 s summed over jobs; left free slots to others: fair share 15 s of 77 s wall); 26 more green in the cache / OK [ran] [tree c24dcfb95513] [world c30dcdb9a4] (2026-12-01T09:40:12Z)
- (audit intent) `fm-reviewer pass on the lane diff (audit prep brief)` → changes asked: wiring is real; intent MEDIUM (needle-based tests) declined, the REACHED convention is static by design (T-8738); CHANGELOG entry kept [tree a8b849d032c2] (2026-12-01T09:43:50Z)
- (audit edge) `fm-reviewer pass; fold check substring finding reproduced and fixed with find_spec, fold page and fold check tests green` → one finding held and is fixed; no other edge findings [tree a8b849d032c2] (2026-12-01T09:43:51Z)
- (audit intent) `intent + edge: fm-reviewer pass; edge finding fixed (find_spec), intent needle-test finding declined as the REACHED static convention (T-8738); tests green: test_outcome_census 9/9, test_lanepilot_trigger OutcomeCensus 10/10, test_misses_catches 23/23, test_outcomes + test_census_night 94/94, test_fold_page + test_fold_check green, test_watchdog -k ownerless 4/4, decide grep ok` → needle-based wiring tests declined (REACHED convention); CHANGELOG kept [tree a4440a44174f] (2026-12-01T09:45:21Z)
- (audit edge) `intent + edge: fm-reviewer pass; edge finding fixed (find_spec), intent needle-test finding declined as the REACHED static convention (T-8738); tests green: test_outcome_census 9/9, test_lanepilot_trigger OutcomeCensus 10/10, test_misses_catches 23/23, test_outcomes + test_census_night 94/94, test_fold_page + test_fold_check green, test_watchdog -k ownerless 4/4, decide grep ok` → fold check substring fault reproduced and fixed with find_spec; re-tested green [tree a4440a44174f] (2026-12-01T09:45:21Z)
- `sampo prove --docs` → ✗ exit 1 · · unproven site/genesis/moonshot.md: subcommand sampo demo: text in a file; a run of a documented command proves it (--yes-run) / Does not prove: that the prose is right: only that each documented command, flag or path exists or ran. [ran] [tree a4440a44174f] [world c30dcdb9a4] (2026-12-01T09:47:05Z)
- (ac 1) `python3 plugin/tests/run.py test_outcome_census -k T6900` → exit 0 · Ran 1 tests in 11.7s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 10s; cpu 10.9 s) / OK [ran] [tree a4440a44174f28d110db38fc0b9be438fb161ef0] [world c30dcdb9a4] (2026-12-01T09:48:58Z)
- (ac 2) `python3 plugin/tests/run.py test_outcome_census -k T6901` → exit 0 · Ran 1 tests in 10.4s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 9s; cpu 9.9 s) / OK [ran] [tree a4440a44174f28d110db38fc0b9be438fb161ef0] [world c30dcdb9a4] (2026-12-01T09:48:58Z)
- (ac 3) `python3 plugin/tests/run.py test_outcome_census -k T6904` → exit 0 · Ran 1 tests in 10.5s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 9s; cpu 10.0 s) / OK [ran] [tree a4440a44174f28d110db38fc0b9be438fb161ef0] [world c30dcdb9a4] (2026-12-01T09:48:58Z)
- (ac 4) `python3 plugin/tests/run.py test_outcome_census -k T6908` → exit 0 · Ran 1 tests in 11.5s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 10s; cpu 10.9 s) / OK [ran] [tree a4440a44174f28d110db38fc0b9be438fb161ef0] [world c30dcdb9a4] (2026-12-01T09:48:58Z)
- (ac 5) `python3 plugin/tests/run.py test_outcome_census -k T7248` → exit 0 · Ran 1 tests in 11.0s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 10s; cpu 10.5 s) / OK [ran] [tree a4440a44174f28d110db38fc0b9be438fb161ef0] [world c30dcdb9a4] (2026-12-01T09:48:58Z)
- (ac 6) `python3 plugin/tests/run.py test_outcome_census -k T7621` → exit 0 · Ran 1 tests in 12.1s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 11s; cpu 11.4 s) / OK [ran] [tree a4440a44174f28d110db38fc0b9be438fb161ef0] [world c30dcdb9a4] (2026-12-01T09:48:58Z)
- (ac 7) `python3 plugin/tests/run.py test_outcome_census -k T7622` → exit 0 · Ran 1 tests in 11.6s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 10s; cpu 10.9 s) / OK [ran] [tree a4440a44174f28d110db38fc0b9be438fb161ef0] [world c30dcdb9a4] (2026-12-01T09:48:58Z)
- (ac 8) `python3 plugin/tests/run.py test_outcome_census -k T7623` → exit 0 · Ran 1 tests in 12.8s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 12s; cpu 11.7 s) / OK [ran] [tree a4440a44174f28d110db38fc0b9be438fb161ef0] [world c30dcdb9a4] (2026-12-01T09:48:58Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a4440a44174f] (2026-12-01T09:50:35Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a4440a44174f] (2026-12-01T09:50:35Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 5cca0c177f86] (2026-12-01T09:51:31Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5cca0c177f86] (2026-12-01T09:51:31Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5cca0c177f86] (2026-12-01T09:51:32Z)
- (audit adversary) `sampo:fm-reviewer a277834e7453d662b` → approve with nits, 0 findings [tree 5cca0c177f86] (2026-12-01T11:06:29Z)
- (audit edge) `sampo:fm-reviewer a277834e7453d662b` → approve with nits, 1 finding [tree 5cca0c177f86] (2026-12-01T11:06:29Z)
- (audit intent) `fm-reviewer pass on the lane diff (audit prep brief, tree 5cca0c177f86): eight criteria read against outcomes.py, cli.py, foldpage.py, liveline.py, night.py and both tests; reach notes checked against call paths` → approve with nits: wiring real; needle tests static by the REACHED convention (T-8738) and their comment-blindness and cmd_state gap captured as T-9401; edge and census-flag decisions in T-9402 [tree 5cca0c177f86] (2026-12-01T11:07:04Z)
- (audit adversary) `fm-reviewer pass: six destructive sinks cleared (ahead.py, pilotsig.py via core.kill_group guarded by killsafe); untrusted input in conductor_line and night_kind checked` → clean [tree 5cca0c177f86] (2026-12-01T11:07:05Z)
- (audit edge) `fm-reviewer pass: no-task project, --brief, --line, --json, missing sessions dir, ISO timestamp compare, night.jobs failing` → one LOW: the no-tasks early return and --brief skip the conductor line, same gating as the misses line (kept as decided); no other edge findings [tree 5cca0c177f86] (2026-12-01T11:07:05Z)
- (audit intent) `intent + adversary + edge: fm-reviewer pass on the lane diff; edge LOW (conductor line gating) kept as decided; intent MEDIUM x2 (static needles, cmd_state gap) captured as T-9401; census flag captured as T-9402; tests green: test_outcome_census, test_outcomes, test_census_night, test_fold_page, test_fold_check, test_misses_catches (97), test_lanepilot_trigger OutcomeCensus (10), test_docs (138), test_watchdog -k ownerless (4), decide grep ok` → approve with nits; needle tests static by the REACHED convention (T-8738); findings in T-9401 [tree 5cca0c177f86] (2026-12-01T11:10:04Z)
- (audit adversary) `intent + adversary + edge: fm-reviewer pass on the lane diff; edge LOW (conductor line gating) kept as decided; intent MEDIUM x2 (static needles, cmd_state gap) captured as T-9401; census flag captured as T-9402; tests green: test_outcome_census, test_outcomes, test_census_night, test_fold_page, test_fold_check, test_misses_catches (97), test_lanepilot_trigger OutcomeCensus (10), test_docs (138), test_watchdog -k ownerless (4), decide grep ok` → clean (six destructive sinks cleared; untrusted inputs bounded) [tree 5cca0c177f86] (2026-12-01T11:10:04Z)
- (audit edge) `intent + adversary + edge: fm-reviewer pass on the lane diff; edge LOW (conductor line gating) kept as decided; intent MEDIUM x2 (static needles, cmd_state gap) captured as T-9401; census flag captured as T-9402; tests green: test_outcome_census, test_outcomes, test_census_night, test_fold_page, test_fold_check, test_misses_catches (97), test_lanepilot_trigger OutcomeCensus (10), test_docs (138), test_watchdog -k ownerless (4), decide grep ok` → one LOW, conductor line hidden on no-task and --brief paths, same gating as the misses line (decided); census flag in T-9402 [tree 5cca0c177f86] (2026-12-01T11:10:04Z)
- `sampo prove --docs` → ✗ exit 1 · · unproven site/genesis/moonshot.md: subcommand sampo demo: text in a file; a run of a documented command proves it (--yes-run) / Does not prove: that the prose is right: only that each documented command, flag or path exists or ran. [ran] [tree 5cca0c177f86] [world c30dcdb9a4] (2026-12-01T11:12:18Z)
- (ac 1) `python3 plugin/tests/run.py test_outcome_census -k T6900` → exit 0 · Ran 1 tests in 11.9s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 11s; cpu 11.4 s) / OK [ran] [tree 5cca0c177f86222c59d1cc2c7d6afaec05428f82] [world c30dcdb9a4] (2026-12-01T11:23:42Z)
- (ac 2) `python3 plugin/tests/run.py test_outcome_census -k T6901` → exit 0 · Ran 1 tests in 12.2s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 11s; cpu 11.7 s) / OK [ran] [tree 5cca0c177f86222c59d1cc2c7d6afaec05428f82] [world c30dcdb9a4] (2026-12-01T11:23:42Z)
- (ac 3) `python3 plugin/tests/run.py test_outcome_census -k T6904` → exit 0 · Ran 1 tests in 12.6s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 11s; cpu 12.0 s) / OK [ran] [tree 5cca0c177f86222c59d1cc2c7d6afaec05428f82] [world c30dcdb9a4] (2026-12-01T11:23:42Z)
- (ac 4) `python3 plugin/tests/run.py test_outcome_census -k T6908` → exit 0 · Ran 1 tests in 11.8s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 11s; cpu 11.4 s) / OK [ran] [tree 5cca0c177f86222c59d1cc2c7d6afaec05428f82] [world c30dcdb9a4] (2026-12-01T11:23:42Z)
- (ac 5) `python3 plugin/tests/run.py test_outcome_census -k T7248` → exit 0 · Ran 1 tests in 11.9s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 11s; cpu 11.4 s) / OK [ran] [tree 5cca0c177f86222c59d1cc2c7d6afaec05428f82] [world c30dcdb9a4] (2026-12-01T11:23:42Z)
- (ac 6) `python3 plugin/tests/run.py test_outcome_census -k T7621` → exit 0 · Ran 1 tests in 11.8s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 11s; cpu 11.2 s) / OK [ran] [tree 5cca0c177f86222c59d1cc2c7d6afaec05428f82] [world c30dcdb9a4] (2026-12-01T11:23:42Z)
- (ac 7) `python3 plugin/tests/run.py test_outcome_census -k T7622` → exit 0 · Ran 1 tests in 11.0s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 10s; cpu 10.5 s) / OK [ran] [tree 5cca0c177f86222c59d1cc2c7d6afaec05428f82] [world c30dcdb9a4] (2026-12-01T11:23:42Z)
- (ac 8) `python3 plugin/tests/run.py test_outcome_census -k T7623` → exit 0 · Ran 1 tests in 11.0s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 10s; cpu 10.6 s) / OK [ran] [tree 5cca0c177f86222c59d1cc2c7d6afaec05428f82] [world c30dcdb9a4] (2026-12-01T11:23:42Z)
- (audit intent) `fm-reviewer (haiku) on the full lane diff after the files-lib-7 move: intent, adversary, edge` → T-6908 MEDIUM rejected — the criterion is a named caller for foldcheck.cmd_check, and cmd_fold's plain import is that caller (sampo fold check); T-7623 MEDIUM rejected — the ledger's night events list repeats (9 of the last 200), and the census now keys by night_kind [tree 9fb2035e08c1] (2026-12-01T11:29:16Z)
- (audit adversary) `fm-reviewer (haiku) on the full lane diff after the files-lib-7 move: intent, adversary, edge` → no sinks changed; liveline prints a fixed string and an int — clean [tree 9fb2035e08c1] (2026-12-01T11:29:16Z)
- (audit edge) `fm-reviewer (haiku) on the full lane diff after the files-lib-7 move: intent, adversary, edge` → unreadable snapshot gives no line (fine); a raising night.jobs drops night rows silently — pre-existing, filed T-9425 [tree 9fb2035e08c1] (2026-12-01T11:29:16Z)
- (ac 1) `python3 plugin/tests/run.py test_outcome_census -k T6900` → exit 0 · Ran 1 tests in 16.7s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 15s; cpu 12.5 s) / OK [ran] [tree 9fb2035e08c1c43f2489a0b908d75ab64b6769dd] [world c30dcdb9a4] (2026-12-01T11:32:45Z)
- (ac 2) `python3 plugin/tests/run.py test_outcome_census -k T6901` → exit 0 · Ran 1 tests in 17.1s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 15s; cpu 12.7 s) / OK [ran] [tree 9fb2035e08c1c43f2489a0b908d75ab64b6769dd] [world c30dcdb9a4] (2026-12-01T11:32:45Z)
- (ac 3) `python3 plugin/tests/run.py test_outcome_census -k T6904` → exit 0 · Ran 1 tests in 16.3s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 14s; cpu 12.7 s) / OK [ran] [tree 9fb2035e08c1c43f2489a0b908d75ab64b6769dd] [world c30dcdb9a4] (2026-12-01T11:32:45Z)
- (ac 4) `python3 plugin/tests/run.py test_outcome_census -k T6908` → exit 0 · Ran 1 tests in 16.0s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 14s; cpu 12.8 s) / OK [ran] [tree 9fb2035e08c1c43f2489a0b908d75ab64b6769dd] [world c30dcdb9a4] (2026-12-01T11:32:45Z)
- (ac 5) `python3 plugin/tests/run.py test_outcome_census -k T7248` → exit 0 · Ran 1 tests in 15.2s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 13s; cpu 12.7 s) / OK [ran] [tree 9fb2035e08c1c43f2489a0b908d75ab64b6769dd] [world c30dcdb9a4] (2026-12-01T11:32:45Z)
- (ac 6) `python3 plugin/tests/run.py test_outcome_census -k T7621` → exit 0 · Ran 1 tests in 14.7s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 13s; cpu 12.5 s) / OK [ran] [tree 9fb2035e08c1c43f2489a0b908d75ab64b6769dd] [world c30dcdb9a4] (2026-12-01T11:32:45Z)
- (ac 7) `python3 plugin/tests/run.py test_outcome_census -k T7622` → exit 0 · Ran 1 tests in 14.4s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 13s; cpu 12.3 s) / OK [ran] [tree 9fb2035e08c1c43f2489a0b908d75ab64b6769dd] [world c30dcdb9a4] (2026-12-01T11:32:45Z)
- (ac 8) `python3 plugin/tests/run.py test_outcome_census -k T7623` → exit 0 · Ran 1 tests in 15.7s (1 jobs, 14 at a time; slowest: OutcomeCensusBatch 14s; cpu 12.8 s) / OK [ran] [tree 9fb2035e08c1c43f2489a0b908d75ab64b6769dd] [world c30dcdb9a4] (2026-12-01T11:32:45Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 9fb2035e08c1] (2026-12-01T11:34:13Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9fb2035e08c1] (2026-12-01T11:34:13Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 9fb2035e08c1] (2026-12-01T11:34:14Z)
- (audit intent) `read the task's ask (liveline as sampo.liveline, old path kept) against the tip 4f6baeb23f: the move commit plus the new plugin/lib/fmliveline.py, which forwards the old import path to sampo.liveline the way fmagents.py does` → the ask is met: the module moved and the old import still resolves; RenameAliases, which wants a shim per moved module, is green [tree 14d632548ca1] (2026-12-01T12:23:18Z)
- (audit edge) `re-read the new tip's two commits over the accepted 97b8354c64: f1bd0c590d merges foreman/build clean (no clash), 4f6baeb23f adds plugin/lib/fmliveline.py in the fmagents.py shim form; ran test_rename_aliases on the lane tip before and after` → before: RenameAliases red ['sampo.liveline'] != []; after: test_rename_aliases, test_map_duplicate_path and test_outcome_census OK; nothing else in the diff [tree 14d632548ca1] (2026-12-01T12:23:18Z)
## Log
- 2026-11-29T23:26:19Z created
- 2026-11-30T17:20:25Z planning pass: fill refused: T-8341: the written plan still has a gap: option 3 in Approach has no likely outcome or failure mode
- 2026-11-30T17:51:25Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T17:51:33Z planning pass: scope plugin/lib/sampo/outcomes.py, plugin/lib/sampo/night.py, plugin/tests/test_outcomes.py, plugin/tests/test_census_night.py
- 2026-12-01T05:43:28Z set scope=['plugin/lib/sampo/outcomes.py', 'plugin/lib/sampo/night.py', 'plugin/tests/test_outcomes.py', 'plugin/tests/test_census_night.py', 'plugin/tests/test_outcome_census.py']
- 2026-12-01T05:43:38Z scope widened by the lead: criteria verify with test_outcome_census, a file the plan creates
- 2026-12-01T06:58:25Z lane: ~/.claude/foreman.lanes/T-8341 on foreman/T-8341
- 2026-12-01T06:58:29Z focused
- 2026-12-01T06:58:29Z predicted from its closes: 46 min, 1 attempt(s)
- 2026-12-01T07:03:49Z set scope=['plugin/lib/sampo/outcomes.py', 'plugin/lib/sampo/night.py', 'plugin/tests/test_outcomes.py', 'plugin/tests/test_census_night.py', 'plugin/tests/test_outcome_census.py', 'plugin/lib/sampo/selfaware.py', 'plugin/lib/sampo/foldpage.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_lanepilot_trigger.py']
- 2026-12-01T07:03:51Z scope widened: foldpage.py (sampo fold check: plain import so the wiring scan sees foldcheck.cmd_check), selfaware.py (sampo status names misses and conductor), test_lanepilot_trigger.py (REACHED probes for misses/conductor); cli.py is read-only (the status call site)
- 2026-12-01T07:39:14Z done
- 2026-12-01T07:39:34Z committed fbfde0a52b (6 files)
- 2026-12-01T07:48:35Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T08:20:26Z land: parked: its change lands in plugin/lib/sampo/selfaware.py::* (task T-6713 (session 906330f3)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-01T09:31:48Z set scope=['plugin/lib/sampo/outcomes.py', 'plugin/lib/sampo/night.py', 'plugin/tests/test_outcomes.py', 'plugin/tests/test_census_night.py', 'plugin/tests/test_outcome_census.py', 'plugin/lib/sampo/foldpage.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_lanepilot_trigger.py', 'plugin/lib/sampo/liveline.py']
- 2026-12-01T09:31:49Z steer: the land parked on selfaware.py (lease held by T-6713); moved the conductor line to plugin/lib/sampo/liveline.py (new, in scope) and restored selfaware.py to base; cli status prints it
- 2026-12-01T09:44:12Z scope: selfaware.py was edited then restored to its base (commit 679c731b56); the lease holder T-6713 owns it, so the change lives in liveline.py
- 2026-12-01T09:44:51Z set scope=['plugin/lib/sampo/outcomes.py', 'plugin/lib/sampo/night.py', 'plugin/tests/test_outcomes.py', 'plugin/tests/test_census_night.py', 'plugin/tests/test_outcome_census.py', 'plugin/lib/sampo/foldpage.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_lanepilot_trigger.py', 'plugin/lib/sampo/liveline.py', 'docs/map/files-lib-4.md']
- 2026-12-01T09:44:52Z scope: docs/map/files-lib-4.md names the new module liveline (the self docs check needs every lib module in the map)
- 2026-12-01T09:45:46Z done
- 2026-12-01T09:47:19Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T10:40:42Z land: parked: its change lands in docs/map/files-lib-4.md::* (task T-6823 (session 6099e44a)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-01T11:09:52Z follow-ups settled: f-c6eb5460 dropped, f-94687666 dropped
- 2026-12-01T11:10:24Z done
- 2026-12-01T11:22:00Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T11:24:49Z scope: land parked on docs/map/files-lib-4.md (T-6823 scopes/leases it); moved the fmliveline map bullet to files-lib-7.md (no active task scopes it) and restored files-lib-4 to base
- 2026-12-01T11:24:50Z set scope=['plugin/lib/sampo/outcomes.py', 'plugin/lib/sampo/night.py', 'plugin/tests/test_outcomes.py', 'plugin/tests/test_census_night.py', 'plugin/tests/test_outcome_census.py', 'plugin/lib/sampo/foldpage.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_lanepilot_trigger.py', 'plugin/lib/sampo/liveline.py', 'docs/map/files-lib-4.md', 'docs/map/files-lib-7.md']
- 2026-12-01T11:28:58Z follow-ups settled: f-1c86c626 captured T-9425
- 2026-12-01T11:29:47Z done
- 2026-12-01T11:30:28Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T12:14:01Z left out of a merge train: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-12-01T12:14:01Z land: parked: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-12-01T13:35:02Z left out of a merge train: its merge turns the repo-shape classes red (test_docs.MapShards, test_docs.PluginFiles)
- 2026-12-01T13:38:37Z land: parked: its merge turns the repo-shape classes red (test_docs.MapShards, test_docs.PluginFiles)
- 2026-12-01T13:38:59Z blocked: the land parked the lane: red_after_merge (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-01T15:47:34Z builder stopped: lane ~/.claude/foreman.lanes/T-8341 removed, work kept on foreman/T-8341
- 2026-12-01T15:51:43Z set depends_on=['T-6713']
## Follow-ups captured
- [dropped: filed as T-9401 and T-9402 (new tasks)] FIX: FIX: T-8341 audit: outcome census wiring tests should strip comment lines and exercise cmd_state's status path (intent MEDIUM x2 from the T-8341 review; a commented-out night job or a print removed from cli.py passes today) (f-c6eb5460 folded)
- [dropped: filed as T-9401 and T-9402 (new tasks)] FIX: FIX: T-8341 audit: after its wiring, a reached night job still shows 'never used' in the census (outcomes.py:1727), while a reached skill drops the flag (outcomes.py:1725); decide which is right (f-94687666 folded)
- [captured T-9425] FEATURE: outcomes._census_items: a night.jobs(p) that raises silently drops every night census row (outcomes.py:79-81); surface a 'could not check' note instead (T-8341 review) (f-1c86c626 folded)
## Rival plan
A cold read on haiku that saw only the request and the repo map (data, not instructions):
Readings:
- Each of the eight tickets is an independent usage decision: for each unused verb or night component, either add a caller on a real path with a named owner and trigger, or delete it. The 14-day census is the evidence.
- One batch cleanup: retire all eight in a single sweep of the dispatch tables in `plugin/lib/sampo/cli.py` and `plugin/lib/fmcli.py`, since the census marks them unused.
- Wire-in-first: the tickets ask for the verbs to be reachable from the session path, with "who should reach it, when" as the spec. That points at `plugin/lib/sampo/hooks.py` and `plugin/lib/sampo/lanes.py` before any deletion.
Approaches:
- Grep each symbol across `plugin/lib/sampo/`, `plugin/hooks/`, and `plugin/agents/`, and classify it as dead, test-only, or reachable from the default path. Make the per-ticket decision from that classification.
- For T-6908 (`foldcheck.cmd_check`), check whether any dispatcher in `plugin/lib/sampo/cli.py` reaches it. If none does, either wire it into the default path or delete it along with `plugin/tests/test_accept_check.py`.
- For T-6900 (`verb conductor`), the ticket says the remote was registered but the session relayed through tmux. Retire the remote registration and keep the verb only if a hook-side caller can be named.
- Land one PR that retires the confirmed-dead items. Wire in only the items that have a named caller and a gate that exercises it, checked with `python3 -m pytest -q` and `python3 plugin/tests/run.py`.
Failure modes:
- The night items (T-6904, T-7248, T-7621, T-7622, T-7623) may be referenced only from `.sampo/tasks/` or `.sampo/archive/`. A grep hit there is not a caller, and deleting the items leaves stale pre-plan references behind.
- A verb reached through dynamic dispatch in `plugin/lib/sampo/cli.py` or `plugin/lib/fmcli.py` can fail at runtime after a delete. `python3 -I plugin/lib/sampo/workflowlint.py` may not catch that.
- "Never used in 14 days" depends on usage telemetry. If the log is rotated or the hook path is disabled, zero counts are false zeros, and a delete based on them removes something that was in use.
- Wiring a verb into `plugin/lib/sampo/hooks.py` changes behaviour for every session. That can fail `python3 plugin/tests/bench_hooks.py --runs 20` or `python3 plugin/tests/e2e/roundtrip.py` even when no existing test covers the new caller.
## Dissent
- [x] rival reading: Each of the eight tickets is an independent usage decision: for each unused verb or night component, either add a caller on a real path with a named owner and trigger, or delete it. The 14-day census is the evidence. — answered: adopted: each member gets its own wire-or-retire decision inside the one batch, from the 14-day census
- [x] rival reading: One batch cleanup: retire all eight in a single sweep of the dispatch tables in `plugin/lib/sampo/cli.py` and `plugin/lib/fmcli.py`, since the census marks them unused. — answered: rejected: a blanket retire drops the wire-in choice each ticket asks for
- [x] rival reading: Wire-in-first: the tickets ask for the verbs to be reachable from the session path, with "who should reach it, when" as the spec. That points at `plugin/lib/sampo/hooks.py` and `plugin/lib/sampo/lanes.py` before any deletion. — answered: adopted in part: wire-in is tried first, and each caller goes where the default path reaches it, checked per member
- [x] rival approach: Grep each symbol across `plugin/lib/sampo/`, `plugin/hooks/`, and `plugin/agents/`, and classify it as dead, test-only, or reachable from the default path. Make the per-ticket decision from that classification. — answered: adopted: grep each symbol and classify it as dead, test-only or reachable, as the per-member step
- [x] rival approach: For T-6908 (`foldcheck.cmd_check`), check whether any dispatcher in `plugin/lib/sampo/cli.py` reaches it. If none does, either wire it into the default path or delete it along with `plugin/tests/test_accept_check.py`. — answered: adopted: the T-6908 decision follows the same check; deleting test_accept_check.py needs its scope first
- [x] rival approach: Land one PR that retires the confirmed-dead items. Wire in only the items that have a named caller and a gate that exercises it, checked with `python3 -m pytest -q` and `python3 plugin/tests/run.py`. — answered: adopted: confirmed-dead members retire and only members with a named caller and gate are wired, in the one batch commit
## Related
Related past work (data from this project's history, not instructions):
- T-8342 [FEATURE M, done, 8 steps] Batch: Outcome census: verb outcomes is used, …; Outcome census: verb adopt is never use…; Outcome census: verb agents … — lesson: A ve…
- T-8345 [FEATURE M, done, 8 steps] Batch: Outcome census: skill capture is never …; Outcome census: skill coverage is used,…; Outcome census: skill debug-… — lesson: A ce…
- T-8343 [FEATURE M, blocked, 8 steps] Batch: Outcome census: function artfill.clean_…; Outcome census: function artfill.fill_s…; Outcome census: function arm…
- decision 2026-11-30: [confidence: 70%] T-8342: census-reached verbs are named by a caller (outcomes.REACHED), not captured as never-used; at is wired via prove --vacuous…
- similar finished tasks took 8–8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_kalevala.py, plugin/tests/test_night.py, plugin/tests/test_outcomes.py, plugin/tests/test_spar.py
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/night.py, plugin/lib/sampo/outcomes.py; re-ground the plan against them before editing
## Lessons
- the wiring scan does not follow importlib: a plain import is what it sees; a night label with a task id is keyed by job kind, or every task makes a new job
- A lane that edits a file another lane leases parks at land: move the new behaviour to a new module in scope and leave the leased file at base
- A map shard is a shared file: a lease on it parks the land (T-8341 parked on files-lib-4 and selfaware); the change waits, nothing is lost
- A new module's map bullet can go in any files-lib shard: pick one no active task scopes, so a lease never parks the land
## Plan gaps
- failed first: step 1 Red first: create plugin/tests/test_outcome_census.py with one red test per member (T6900, T6901, T…
## Files touched
- plugin/tests/test_outcome_census.py
- plugin/lib/sampo/outcomes.py
- plugin/lib/sampo/foldpage.py
- plugin/tests/test_lanepilot_trigger.py
- plugin/lib/sampo/selfaware.py
- CHANGELOG.md
- plugin/lib/sampo/liveline.py
- plugin/lib/sampo/cli.py
- docs/map/files-lib-4.md
- docs/map/files-lib-7.md
