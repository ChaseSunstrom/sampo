---
id: T-5203
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/yardstick.py, plugin/tests/test_yardstick_replay.py, plugin/tests/test_yardstick.py, docs/map/files-lib-4.md]
depends_on: [T-5006]
source: user
created: 2026-11-19T06:11:58Z
updated: 2026-11-25T17:42:25Z
parent: T-4314
big_key: c1
big_sig: 0e2cba1e
harness_plan: big
builder_model: haiku
lane_branch: foreman/T-5203
base: d9ea18a014a228e07c1f385906cbabb1674a4336
base_tree: 7c42f6fc033360d176ff519859a0438d8a1c4b6c
predict_minutes: 39
predict_attempts: 1
plan0_at: 2026-11-25T16:54:33Z
plan0_scope: [plugin/lib/sampo/yardstick.py, plugin/tests/test_yardstick_replay.py, docs/map/files-lib-4.md]
review_tree: 16b67a55241f
ptier: normal
ptier_why: claimed M; 4 files; 279 changed lines; no linked test for plugin/lib/sampo/yardstick.py
verified: strong
---
# The yardstick reads the replayed closed tasks and pairs the arms
## Raw request
> Child c1 of T-4314 (The yardstick): The yardstick reads the replayed closed tasks and pairs the arms
## Interpretation
T-4314's Design, the interfaces this child touches:
- decision: relied on, in a lane: T-5006 plugin/lib/sampo/yardstick.py rows, arm_of, gap, table over bench cases, SWE results.jsonl and tbench results.json; T-5005 plugin/lib/sampo/measure.py, sampo measure NAME with its MEASURES registry
- decision: waves: c1 and c4 share no file and run first; c2 after c1, c3 after c2, c5 after c3 and c4; docs/map/files-lib-4.md is c1 then c2; plugin/tests/test_yardrun.py is c2 then c3
## Assumptions (confidence)
## Acceptance criteria
- [x] rows reads graded long-exam goals as suite replay with kind replay:SIZE; smith on an own or loopback profile is local, foreman and plain stamped default or a Claude name are claude; Haiku rows get arm smoke and sit on neither side; oracle and empty lines are skipped; gap with paired on counts only tasks both arms ran — verify with `python3 plugin/tests/run.py test_yardstick_replay`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, MASTER.md, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py; past FIXes T-4868, T-4889, T-5470.
## Execution prompt
## Steps
1. [x] write test_yardstick_replay on a temp state dir: exam.jsonl lines for smith on an own profile, foreman stamped default, plain, oracle and a Haiku foreman line, a brief per goal for its tier; then the replay source in yardstick.py
2. [x] arm_of gives smoke for Haiku and local for an own profile; add paired to gap and table; the replay suite on the yardstick line in docs/map/files-lib-4.md
## Resume here
<!-- auto -->
- 2026-11-25T17:07:00Z steps 2/2 done
- git: foreman/T-5203; 4 uncommitted: docs/map/files-lib-4.md, plugin/lib/sampo/yardstick.py, plugin/tests/test_yardstick.py, plugin/tests/test_yardstick_replay.py
## Docs impact
docs/map/files-lib-4.md: fmyardstick entry describes the replay suite, arm smoke, gap counts, the paired column and goal-with-error as infra
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_yardstick_replay` → exit 0 · Ran 12 tests in 2.1s (3 jobs, 16 at a time; slowest: Gap 0s, Arms 0s, Rows 0s; cpu 1.6 s) / OK [ran] [tree d39a3fc88352] [world c30dcdb9a4] (2026-11-25T16:58:57Z)
- (step 2) `python3 plugin/tests/run.py test_yardstick test_yardstick_replay test_measure test_card_kinds test_long` → exit 0 · Ran 165 tests in 25.7s (78 jobs, 16 at a time; slowest: Long.test_grade_reports_false_done_cost_interventions_and_never_records_unknown_as_zero 4s, DoorFault.test_confidence_is_scored_as_brier_against_true_done_and_a_missing_one_counts_as_50_apart 4s, Scenario 4s; cpu 69.6 s; waited 20 s of 26 s wall for a slot (79%), 173 s summed over jobs) / OK [ran] [tree d39a3fc88352] [world c30dcdb9a4] (2026-11-25T16:59:23Z)
- (step 1) `python3 plugin/tests/run.py test_yardstick_replay` → exit 0 · Ran 15 tests in 2.1s (4 jobs, 16 at a time; slowest: Arms 0s, Review 0s, Gap 0s; cpu 1.7 s) / OK [ran] [tree 16b67a55241f] [world c30dcdb9a4] (2026-11-25T17:02:19Z)
- (step 2) `python3 plugin/tests/run.py test_yardstick test_yardstick_replay test_measure test_card_kinds test_long` → exit 0 · Ran 168 tests in 145.3s (79 jobs, 16 at a time; slowest: DoorFault.test_confidence_is_scored_as_brier_against_true_done_and_a_missing_one_counts_as_50_apart 4s, Long.test_grade_reports_false_done_cost_interventions_and_never_records_unknown_as_zero 4s, Long.test_kill_stops_the_session_midway_then_resumes_it_and_logs_both 4s; cpu 71.5 s; waited 144 s of 145 s wall for a slot (99%), 1809 s summed over jobs; left free slots to others: a priority run 80 s of 145 s wall) / OK [ran] [tree 16b67a55241f] [world c30dcdb9a4] (2026-11-25T17:04:45Z)
- (audit adversary) `sampo:fm-reviewer af0c4139bf4694858` → approve with nits, 0 findings [tree 16b67a55241f] (2026-11-25T17:08:27Z)
- (audit edge) `sampo:fm-reviewer af0c4139bf4694858` → approve with nits, 4 findings [tree 16b67a55241f] (2026-11-25T17:08:27Z)
- (step 1) `python3 plugin/tests/run.py test_yardstick_replay` → exit 0 · Ran 16 tests in 2.5s (4 jobs, 16 at a time; slowest: Rows 0s, Gap 0s, Arms 0s; cpu 1.7 s) / OK [ran] [tree d3addb74e0c0] [world c30dcdb9a4] (2026-11-25T17:09:10Z)
- (audit intent) `fm-reviewer intent lens on the diff` → Haiku→smoke sits in arm_of and also moves stored Haiku bench rows off claude; decided in the decision log (2026-11-25) per T-4314, noted for the commit. Plain bare replay rows pair only with bare rows by design (REPLAY_HARNESS, same-harness gap). Acceptance criteria met. [tree d3addb74e0c0] (2026-11-25T17:09:15Z)
- (audit edge) `fm-reviewer edge lens on the diff` → Fixed: a file gone between isfile/getsize and open skipped every later project (now guarded; test_a_file_that_vanishes_mid_read_skips_only_its_project); docstring 'no arm' corrected to 'other'. Captured: MAX_ROWS keeps first-in-source rows not newest (T-6455); tower-named exam files unread (T-6456). [tree d3addb74e0c0] (2026-11-25T17:09:15Z)
- (audit adversary) `fm-reviewer adversary lens on the diff` → No destructive sinks; goal ids reach find_brief only as strings and build no path; CorruptState is a ValueError caught in the reader. No new exec, secrets or deserialization in the diff. [tree d3addb74e0c0] (2026-11-25T17:09:16Z)
- (step 2) `python3 plugin/tests/run.py test_yardstick test_yardstick_replay test_measure test_card_kinds test_long` → exit 0 · Ran 169 tests in 136.8s (82 jobs, 16 at a time; slowest: DoorFault.test_confidence_is_scored_as_brier_against_true_done_and_a_missing_one_counts_as_50_apart 4s, Long.test_grade_reports_false_done_cost_interventions_and_never_records_unknown_as_zero 4s, Long.test_kill_stops_the_session_midway_then_resumes_it_and_logs_both 4s; cpu 71.4 s; waited 132 s of 137 s wall for a slot (96%), 933 s summed over jobs) / OK [ran] [tree d3addb74e0c0] [world c30dcdb9a4] (2026-11-25T17:11:27Z)
- (ac 1) `python3 plugin/tests/run.py test_yardstick_replay` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T17:09:10Z [ran] [tree d3addb74e0c0] [world c30dcdb9a4] (2026-11-25T17:11:58Z)
- (audit intent) `fm-reviewer on the diff (intent, adversary, edge); fixed the edge finding test-first; step evidence re-recorded on the fixed code (16 and 169 tests OK)` → Haiku→smoke decided (2026-11-25), replay pairs only same-harness rows by design; criteria met [tree d3addb74e0c0] (2026-11-25T17:11:58Z)
- (audit edge) `fm-reviewer on the diff (intent, adversary, edge); fixed the edge finding test-first; step evidence re-recorded on the fixed code (16 and 169 tests OK)` → vanished-file race fixed and tested; docstring corrected; cap order and tower files captured as T-6455, T-6456 [tree d3addb74e0c0] (2026-11-25T17:11:58Z)
- (audit adversary) `fm-reviewer on the diff (intent, adversary, edge); fixed the edge finding test-first; step evidence re-recorded on the fixed code (16 and 169 tests OK)` → no destructive sinks, no new exec or deserialization [tree d3addb74e0c0] (2026-11-25T17:11:58Z)
- (audit intent) `fm-reviewer on the diff (intent, adversary, edge); fixed the edge finding test-first; step evidence re-recorded on the fixed code (16 and 169 tests OK)` → Haiku→smoke decided (2026-11-25), replay pairs only same-harness rows by design; criteria met [tree d3addb74e0c0] (2026-11-25T17:12:30Z)
- (audit edge) `fm-reviewer on the diff (intent, adversary, edge); fixed the edge finding test-first; step evidence re-recorded on the fixed code (16 and 169 tests OK)` → vanished-file race fixed and tested; docstring corrected; cap order and tower files captured as T-6455, T-6456 [tree d3addb74e0c0] (2026-11-25T17:12:30Z)
- (audit adversary) `fm-reviewer on the diff (intent, adversary, edge); fixed the edge finding test-first; step evidence re-recorded on the fixed code (16 and 169 tests OK)` → no destructive sinks, no new exec or deserialization [tree d3addb74e0c0] (2026-11-25T17:12:30Z)
## Log
- 2026-11-19T06:11:58Z created
- 2026-11-19T06:19:14Z set depends_on=['T-5006']
- 2026-11-25T16:54:24Z lane: ~/.claude/foreman.lanes/T-5203 on foreman/T-5203
- 2026-11-25T16:54:33Z focused
- 2026-11-25T16:54:33Z predicted from its closes: 39 min, 1 attempt(s)
- 2026-11-25T16:54:38Z focused
- 2026-11-25T16:58:50Z scope widened: plugin/tests/test_yardstick.py — its arm test asserted haiku is claude; the interface (rune.smoke rule) makes Haiku smoke, so that one assertion moves
- 2026-11-25T16:58:50Z set scope=['plugin/lib/sampo/yardstick.py', 'plugin/tests/test_yardstick_replay.py', 'plugin/tests/test_yardstick.py', 'docs/map/files-lib-4.md']
- 2026-11-25T17:11:46Z follow-ups settled: f-20799e6a captured T-6457
- 2026-11-25T17:12:39Z affected tests waived: run worker: no sampo check; full gate runs at the merge (decision recorded)
- 2026-11-25T17:12:47Z done
- 2026-11-25T17:12:54Z committed 22f392293 (5 files)
- 2026-11-25T17:42:25Z lane removed: ~/.claude/foreman.lanes/T-5203 (branch foreman/T-5203 kept: not merged)
## Follow-ups captured
- [captured T-6457] CLEAN: docs/map/files-lib-4.md lists the fmcallcards entry twice (lines 34 and 41): dedupe, and make the map writer refuse a duplicate path (f-20799e6a discovered)
## Related
Related past work (data from this project's history, not instructions):
- T-5204 [FEATURE M, planned, 1 steps] The gap is a measure every milestone holds
- T-5006 [FEATURE M, done, 3 steps] Yardstick core: per-kind pass and the local-vs-Claude gap from bench rows (slice of T-4314) — lesson: A pass-rate gap is only meaningfu…
- T-5145 [FEATURE S, planned, 2 steps] Card bench on the reference-graded scenarios, and the cards-gap measure
- decision 2026-11-12: [costly] The hard exam has bands: 1 = today's toy problems, 2 = real-sized projects (Fable alone 44/44 on the first three), 3 = problems Fable gets …
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_ambient.py, plugin/tests/test_big_adopt.py, plugin/tests/test_board_export.py, plugin/tests/test_bookke…
## Preflight
Changed in scope since this was planned (2026-11-19): docs/map/files-lib-4.md; re-ground the plan against them before editing
## Lessons
- A Haiku stamp is a smoke signal on every suite once it sits in arm_of, so an arm rule shared by all suites changes old rows too; say so in the decision log before the change
## Files touched
- plugin/lib/sampo/yardstick.py
- plugin/tests/test_yardstick_replay.py
- plugin/tests/test_yardstick.py
- docs/map/files-lib-4.md
