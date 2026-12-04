---
id: T-6621
type: FIX
tier: M
status: blocked
priority: normal
scope: [plugin/tests/test_exam.py, plugin/tests/test_code.py, plugin/tests/test_showpieces.py, plugin/tests/test_site.py, plugin/tests/test_callcards.py, plugin/tests/test_fast_equiv.py]
depends_on: [T-1738, T-2529, T-2554, T-3016, T-3160, T-3586, T-3672]
source: discovered
created: 2026-11-26T01:49:41Z
updated: 2026-12-01T04:55:49Z
asked: derived
batch: [T-3182, T-3183, T-3412, T-3413, T-3414, T-3415, T-5802, T-5803]
base: 968cb0bc57565f1b0be480fd864299d6b548bb80
base_tree: a75771d4d4a339bc7dd10267ac54d5142b535507
predict_minutes: 34
predict_attempts: 1
plan0_at: 2026-12-01T03:29:17Z
plan0_scope: [plugin/tests/test_exam.py, plugin/tests/test_code.py, plugin/tests/test_showpieces.py, plugin/tests/test_site.py, plugin/tests/test_callcards.py, plugin/tests/test_fast_equiv.py]
builder_model: haiku
recoveries: [run_unfinished@2026-12-01T04:29:32Z]
paused_tree: daecfa4756959396cdbdb2f32d9ce33ebb1c7dbc
---
# Batch: Re-verify failed for T-2554 (6d3278): p…; Re-verify failed for T-2529 (75ef36):…; Re-verify failed for T-3016 (5…
## Raw request
> T-3182: Re-verify failed for T-2554 (6d3278): python3 plugin/tests/run.py test_exam (now ✗ exit 124 (timed out after 120s) · timed out after 120s; queued by 8d69aa6cf… A local-model arm for the next-request prediction: booked as a local row, scored beside the transition guess and the ba…)
> T-3183: Re-verify failed for T-2529 (75ef36):… (now ✗ exit 124 (timed out after 120s) · timed out after 120s; queued by 8d69aa6cf… A local-model arm for the next-request prediction: booked as a local row, scored beside the transition guess and the ba…)
> T-3412: Re-verify failed for T-3016 (58d819): python3 plugin/tests/run.py test_code (now ✗ exit 1 · Ran 452 tests in 108.5s (187 jobs, 16 at a time; slowest: Worker 63s, CodeFakes.test_tty_prompt 10s, CodeFakes.test_silent 9s) / FAILED (1 classes: test_code_worker.Worker); queued by 2de15c35a… Smith --reason arms: the first live comparison filed (T-3006))
> T-3413: Re-verify failed for T-1738 (b1e01b): python3 plugin/tests/run.py test_showpieces.Graph (now ✗ exit 1 · Ran 25 tests in 108.0s (2 jobs, 16 at a time; slowest: Graph 2s, GraphBrowser 0s) / FAILED (1 classes: test_showpieces.GraphBrowser); queued by 732c3ca68… Changelog line for T-3047)
> T-3414: Re-verify failed for T-1738 (9e2315): python3 plugin/tests/run.py test_site (now ✗ exit 1 · Ran 53 tests in 108.2s (33 jobs, 16 at a time; slowest: CardsPage 13s, Built 10s, Proof 1s) / FAILED (15 classes: test_site_landing.Landing, test_site.Header, test_site_hero.Session, test_site_build.L; queued by 732c3ca68… Changelog line for T-3047)
> T-3415: Re-verify failed for T-3160 (ff3fac): python3 plugin/tests/run.py test_callcards (now ✗ exit 1 · Ran 41 tests in 108.2s (27 jobs, 16 at a time; slowest: Confinement.test_a_process_left_behind_cant_change_the_checked_output 3s, Calls 1s, Confinement.test_a_run_filling_its_scratch_is_stopped 0s) / ; queued by 06b9f0f46… Close T-3213)
> T-5802: Re-verify failed for T-3672 (c5451b): nice -n 19 python3 plugin/tests/run.py test_cli… (now ✗ exit 1 · not run class: test_rename_scan.RenameScan.test_fm_spelling_pattern / not run class: test_cli.OutJson; queued by 774dacdb9… Watch: ignored files only when local data; a failing git lists nothing and says so (T-4301))
> T-5803: Re-verify failed for T-3586 (7291dc): python3 plugin/tests/test_fast_equiv.py (now ✗ exit 1 · Ran 61 tests in 102.160s / FAILED (failures=1); queued by 063b1a1f0… T-3051 review: calibrated shingle predict bar, read-only status, retry back-off, busy-lock fallback)
## Interpretation
Reading 1: do T-3182, T-3183, T-3412, T-3413, T-3414, T-3415, T-5802, T-5803 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6621. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3182: Re-verify failed for T-2554 (6d3278): python3 plugin/tests/run.py test_exam works
- [ ] T-3183: Re-verify failed for T-2529 (75ef36):… works
- [ ] T-3412: Re-verify failed for T-3016 (58d819): python3 plugin/tests/run.py test_code works
- [ ] T-3413: Re-verify failed for T-1738 (b1e01b): python3 plugin/tests/run.py test_showpieces.Graph works
- [ ] T-3414: Re-verify failed for T-1738 (9e2315): python3 plugin/tests/run.py test_site works
- [ ] T-3415: Re-verify failed for T-3160 (ff3fac): python3 plugin/tests/run.py test_callcards works
- [ ] T-5802: Re-verify failed for T-3672 (c5451b): nice -n 19 python3 plugin/tests/run.py test_cli… works
- [ ] T-5803: Re-verify failed for T-3586 (7291dc): python3 plugin/tests/test_fast_equiv.py works
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/callcards.py, plugin/native/crates/sampo-fast/src/main.rs, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py, CHANGELOG.md; past FIXes T-5813, T-6677, T-8761.
## Execution prompt
## Steps
1. [x] T-3182: Re-verify failed for T-2554 (6d3278): python3 plugin/tests/run.py test_exam
2. [x] T-3183: Re-verify failed for T-2529 (75ef36):…
3. [ ] T-3412: Re-verify failed for T-3016 (58d819): python3 plugin/tests/run.py test_code  <- CURRENT
4. [x] T-3413: Re-verify failed for T-1738 (b1e01b): python3 plugin/tests/run.py test_showpieces.Graph
5. [ ] T-3414: Re-verify failed for T-1738 (9e2315): python3 plugin/tests/run.py test_site
6. [x] T-3415: Re-verify failed for T-3160 (ff3fac): python3 plugin/tests/run.py test_callcards
7. [x] T-5802: Re-verify failed for T-3672 (c5451b): nice -n 19 python3 plugin/tests/run.py test_cli…
8. [x] T-5803: Re-verify failed for T-3586 (7291dc): python3 plugin/tests/test_fast_equiv.py
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_exam` → exit 0 · Ran 6 tests in 64.5s (6 jobs, 14 at a time; slowest: FindCli.test_exam_finders_arm_runs_fm_find 7s, FindCli.test_exam_finders_arm_names_the_worst_first 1s, Oracle 1s; cpu 33.7 s; waited 9 s of 65 s wall for a slot (15%), 35 s summed over jobs); 329 more green in the cache / OK [ran] [tree a75771d4d4a3] [world c30dcdb9a4] (2026-12-01T03:45:46Z)
- (step 2) `python3 plugin/tests/run.py test_exam -k without_setuptools` → exit 0 · Ran 1 tests in 4.1s (1 jobs, 14 at a time; slowest: ProofKinds 1s; cpu 1.5 s) / OK [ran] [tree a75771d4d4a3] [world c30dcdb9a4] (2026-12-01T03:46:52Z)
- (step 4) `python3 plugin/tests/run.py test_showpieces.Graph` → exit 0 · Ran 0 tests in 6.9s (0 jobs, 14 at a time; slowest: ; cpu 4.9 s); 29 more green in the cache / OK [ran] [tree a75771d4d4a3] [world c30dcdb9a4] (2026-12-01T04:17:38Z)
- (step 5) `python3 plugin/tests/run.py test_site` → ✗ exit 1 · Ran 49 tests in 104.7s (22 jobs, 14 at a time; slowest: Built 14s, Landing 14s, Header 14s; cpu 97.5 s; waited 83 s of 105 s wall for a slot (79%), 756 s summed over jobs; left free slots to others: a priority run 14 s of 105 s wall); 102 more green in the cache / FAILED (1 classes: test_site_build.ModelBench) · lane ~/.claude/foreman.lanes/T-6621 not used (its branch is merged here or not checked out there): ran in ~/.claude/foreman [ran] [tree 9f811157ed2d] [world c30dcdb9a4] (2026-12-01T04:32:46Z)
- (step 6) `python3 plugin/tests/run.py test_callcards` → exit 0 · Ran 212 tests in 188.6s (58 jobs, 14 at a time; slowest: Seeds.test_the_ten_seed_cards_across_code_svg_docs_config_and_git_load_and_pass_their_tests 9s, Chain 5s, Apply 5s; cpu 52.0 s; waited 176 s of 189 s wall for a slot (93%), 1386 s summed over jobs; left free slots to others: a priority run 3 s of 189 s wall) / OK · lane ~/.claude/foreman.lanes/T-6621 not used (its branch is merged here or not checked out there): ran in ~/.claude/foreman [ran] [tree daecfa475695] [world c30dcdb9a4] (2026-12-01T04:46:08Z)
- (step 3) `python3 plugin/tests/run.py test_code` → ✗ exit 1 · Ran 434 tests in 821.9s (314 jobs, 14 at a time; slowest: Worker 166s, CodeFakes.test_hang 11s, CodeFakes.test_tty_prompt 11s; cpu 796.7 s; waited 561 … summed over jobs; left free slots to others: a priority run 123 s of 822 s wall); 299 more green in the cache; joined 6 classes from a run beside this one (test_code_tui.HostileWidth, test_guard_evasions.InterpreterSystemWritesRoundThree, test_guard_exec_vectors.ExecVectors, +3 more: 9 of this run's tests) / FAILED (2 classes: test_code_planner.VerifyDoor.test_verify_door_at_the_gate_is_asked_again_with_the_path_named, test_code_worker.Worker) · lane ~/.claude/foreman.lanes/T-6621 not used (its branch is merged here or not checked out there): ran in ~/.claude/foreman [ran] [tree daecfa475695] [world c30dcdb9a4] (2026-12-01T04:46:35Z)
- (step 7) `nice -n 19 python3 plugin/tests/run.py test_cli test_rename_scan` → exit 0 · Ran 193 tests in 178.1s (106 jobs, 14 at a time; slowest: RenameScan.test_no_fm_only_command_regex 11s, RenameScan.test_no_library_code_hardcodes_the_old_mirror_name 7s, CaptureAndIntake 7s; cpu 131.3 s; waited 143 s of 178 s wall for a slot (81%), 1565 s summed over jobs; left free slots to others: a priority run 23 s of 178 s wall); 45 more green in the cache / OK · lane ~/.claude/foreman.lanes/T-6621 not used (its branch is merged here or not checked out there): ran in ~/.claude/foreman [ran] [tree daecfa475695] [world c30dcdb9a4] (2026-12-01T04:49:17Z)
- (step 8) `python3 plugin/tests/test_fast_equiv.py` → exit 0 · Ran 69 tests in 224.694s / OK · lane ~/.claude/foreman.lanes/T-6621 not used (its branch is merged here or not checked out there): ran in ~/.claude/foreman [ran] [tree daecfa475695] [world c30dcdb9a4] (2026-12-01T04:53:07Z)
## Log
- 2026-11-26T01:49:41Z created
- 2026-12-01T03:23:46Z set scope=['plugin/tests/test_exam.py', 'plugin/tests/test_code.py', 'plugin/tests/test_showpieces.py', 'plugin/tests/test_site.py', 'plugin/tests/test_callcards.py', 'plugin/tests/test_fast_equiv.py']
- 2026-12-01T03:29:14Z lane: ~/.claude/foreman.lanes/T-6621 on foreman/T-6621
- 2026-12-01T03:29:17Z focused
- 2026-12-01T03:29:17Z predicted from its closes: 34 min, 1 attempt(s)
- 2026-12-01T03:29:43Z focused
- 2026-12-01T04:55:16Z blocked: Not done: 6 of 8 steps green (T-3182/3183/3413 earlier; now T-3415 test_callcards 212 ok, T-5802 test_cli+test_rename_scan 193 ok, T-5803 test_fast_equiv 69 ok). Still red: step 3 T-3412 test_code (2 classes: test_code_planner.VerifyDoor.test_verify_door_at_the_gate_is_asked_again_with_the_path_named fails with fake model 'script exhausted'; test_code_worker.Worker runs 0 tests and times out at ~100s). Step 5 T-3414 test_site (test_site_build.ModelBench: research/models/bench.jsonl missing; it is gitignored, machine-local, produced by 'sampo exam models --verifier'). Decision: did not fake the bench file or skip the test. Lane fix: .git registry for T-6621 was missing and 3147 tracked files were absent; restored from base a75771d4d4a3 (no local edits lost).
- 2026-12-01T04:55:49Z lane removed: ~/.claude/foreman.lanes/T-6621; ended 2 leftover processes: python3
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8284 [FIX M, blocked, 8 steps] Batch: Re-verify failed for T-2788 (45025f): t…; Re-verify failed for T-5594 (14c641): p…; Re-verify failed for T-3285 …
- T-6740 [PERFORMANCE M, blocked, 6 steps] Batch: PERF: what still makes one edit rerun h…; PERF: the suite's slowest classes hold …; A lease on cli._build_parser…
- T-6681 [FIX M, active, 9 steps] Batch: Train smart blame (T-3602) blamed T-365…; FIX: merge train 4 left T-3931 out on a…; test_left_out prints a Resou… — lesson: Mod te…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/tests/test_callcards.py, plugin/tests/test_exam.py, plugin/tests/test_fast_equiv.py; re-ground the plan against them before editing
