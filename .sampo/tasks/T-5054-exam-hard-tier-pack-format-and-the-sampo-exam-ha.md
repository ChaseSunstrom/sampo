---
id: T-5054
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/examgrade.py, plugin/tests/test_exam_hard_grade.py]
depends_on: []
source: user
created: 2026-11-18T23:12:19Z
updated: 2026-12-02T15:00:52Z
builder_model: haiku
base: 9060bbf7f5d04f0af64d9ccab69dbfabacc4f519
base_tree: ccf71c3514cf2c810fcd308ed11cda1b755f2307
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-18T23:13:07Z
plan0_scope: []
inferred_deps: [T-4419]
inferred_why: T-4419: named in its request
reviewed_tip: 666b08cfdcf44be24b29ba8ebcd1bf46ba7c5ffb
recoveries: [red_after_merge@2026-11-21T21:35:12Z, uncommitted@2026-11-22T01:20:30Z, run_unfinished@2026-12-02T02:42:02Z]
plan_verify: [python3 plugin/tests/run.py test_draft_verify, sampo research show brainstorm-20261130-intelligence]
review_tree: 1170c15e0d02
changes_asked: a9bed3af92397c105
changes_asked_at: 2026-12-02T02:49:54Z
changes_asked_tree: 02d3e444ec2b
ptier: normal
ptier_why: claimed M; 7 files; 939 changed lines; no linked test for plugin/lib/fmexamhard.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/examhard.py, 1 left out
verified: strong
accepted_tip: 666b08cfdcf44be24b29ba8ebcd1bf46ba7c5ffb
accepted_at: 1796180812.9
pilot_outcome: accepted
pilot_reason: 
builder_returned: 2026-12-02T03:38:58Z
returned_tip: 666b08cfdcf44be24b29ba8ebcd1bf46ba7c5ffb
lane_stop: merged 2026-12-02T14:59:48Z
lane_stop_tip: 666b08cfdcf44be24b29ba8ebcd1bf46ba7c5ffb
---
# Exam hard tier: pack format and the sampo exam hard check/status validator (slice of T-4419)
## Raw request
> Exam hard tier: pack format and the sampo exam hard check/status validator (slice of T-4419)
## Interpretation
Reading 1 (chosen): the sampo side of T-4419 step 1 is a new pure module with an injectable runner, tested with temp dirs and placeholders. Reading 2 (ruled out): reuse the prototype outside the repo, because it is machine-local and off limits.
## Assumptions (confidence)
## Acceptance criteria
- [x] check admits a pack only when start fails every fix check, reference passes each check 3 times, do-nothing scores zero, no hidden file in the start tree; each refusal names its check — verify with `python3 plugin/tests/run.py test_exam_hard_check`
- [x] sampo exam hard status lists packs and admitted state from machine-local state — verify with `python3 plugin/tests/run.py test_exam_hard_check`
## Non-goals
## Approach (options → choice → why)
1) use what exists: extend louhi.py exam code; likely outcome: a 4000-line file grows and merges conflict. 2) do less: spec only; fails if: the criteria need running code. 3) new module plugin/lib/sampo/examhard.py with a thin cli wire; fails if: cli wiring clashes with the exam action list. Choice 3 (85%): isolated, testable, additive per the task rollback.
## Risks and rollback
Blast radius (sampo graph blast): unknown, no co-change history for plugin/lib/sampo/examgrade.py, plugin/tests/test_exam_hard_grade.py.
## Execution prompt
## Steps
1. [x] new module plugin/lib/sampo/examhard.py: pack layout (pack.json, request.txt, start/, reference/, checks), load_pack, check_pack with injectable runner
2. [x] wire sampo exam hard check|status in cli.py with tests using temp dirs
## Resume here
<!-- auto -->
- 2026-12-02T02:49:00Z steps 2/2 done
- git: foreman/T-5054; 0 uncommitted
## Docs impact
docs/map and MASTER.md T-5054 entries from round 1 stand; round 3 adds only a constant and no module, so no further doc change
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_exam_hard_check` → ✗ exit 1 · Ran 30 tests in 58.6s (3 jobs, 8 at a time; slowest: Status 5s, Refuse 1s, Admit 1s; cpu 10.4 s; waited 40 s of 59 s wall for a slot (69%), 47 s summed over jobs) / FAILED (1 classes: test_exam_hard_check.Refuse) [ran] [tree 6952cb433563] [world c30dcdb9a4] (2026-11-18T23:18:09Z)
- (ac 2) `python3 plugin/tests/run.py test_exam_hard_check` → ✗ exit 1 · Ran 30 tests in 58.6s (3 jobs, 8 at a time; slowest: Status 5s, Refuse 1s, Admit 1s; cpu 10.4 s; waited 40 s of 59 s wall for a slot (69%), 47 s summed over jobs) / FAILED (1 classes: test_exam_hard_check.Refuse) [ran] [tree 6952cb433563] [world c30dcdb9a4] (2026-11-18T23:18:09Z)
- (ac 1) `python3 plugin/tests/run.py test_exam_hard_check` → exit 0 · Ran 30 tests in 18.0s (9 jobs, 8 at a time; slowest: Status.test_check_without_a_name_checks_every_pack_and_exits_1_if_any_is_refused 1s, Refuse 1s, Status.test_a_second_check_replaces_the_record_and_a_second_run_changes_nothing_else 1s; cpu 8.4 s; waited 7 s of 18 s wall for a slot (38%), 30 s summed over jobs) / OK [ran] [tree 572dfe715f22] [world c30dcdb9a4] (2026-11-18T23:18:39Z)
- (ac 2) `python3 plugin/tests/run.py test_exam_hard_check` → exit 0 · Ran 30 tests in 18.0s (9 jobs, 8 at a time; slowest: Status.test_check_without_a_name_checks_every_pack_and_exits_1_if_any_is_refused 1s, Refuse 1s, Status.test_a_second_check_replaces_the_record_and_a_second_run_changes_nothing_else 1s; cpu 8.4 s; waited 7 s of 18 s wall for a slot (38%), 30 s summed over jobs) / OK [ran] [tree 572dfe715f22] [world c30dcdb9a4] (2026-11-18T23:18:39Z)
- (step 2) `python3 plugin/tests/run.py test_exam_hard_check` → exit 0 · Ran 30 tests in 18.0s (9 jobs, 8 at a time; slowest: Status.test_check_without_a_name_checks_every_pack_and_exits_1_if_any_is_refused 1s, Refuse 1s, Status.test_a_second_check_replaces_the_record_and_a_second_run_changes_nothing_else 1s; cpu 8.4 s; waited 7 s of 18 s wall for a slot (38%), 30 s summed over jobs) / OK [ran] [tree 572dfe715f22] [world c30dcdb9a4] [rewound] (2026-11-18T23:18:39Z)
- (step 1) `python3 plugin/tests/run.py test_exam_hard_check -k Admit` → exit 0 · Ran 4 tests in 3.4s (1 jobs, 8 at a time; slowest: Admit 1s; cpu 1.1 s) / OK [ran] [tree 39cabfcaf786] [world c30dcdb9a4] [rewound] (2026-11-18T23:19:04Z)
- (step 2) `python3 plugin/tests/run.py test_exam_hard_check` → exit 0 · Ran 30 tests in 19.5s (3 jobs, 8 at a time; slowest: Status 6s, Refuse 1s, Admit 1s; cpu 7.6 s; waited 7 s of 19 s wall for a slot (36%), 13 s summed over jobs) / OK [ran] [tree 39cabfcaf786] [world c30dcdb9a4] [rewound] (2026-11-18T23:19:29Z)
- (step 2) `python3 plugin/tests/run.py test_exam_hard_check` → exit 0 · Ran 4 tests in 12.0s (1 jobs, 8 at a time; slowest: Admit 1s; cpu 5.8 s); 28 more green in the cache / OK [ran] [tree e58486f5c4bf] [world c30dcdb9a4] [rewound] (2026-11-18T23:39:51Z)
- (audit intent) `Read diff against both criteria and title; traced check_pack refusal order and status output` → Criteria met; two findings (status of layout refusal, stray folder aborting check-all) fixed in 8b2b4a240 with tests [tree 5594a56bf914] (2026-11-18T23:40:25Z)
- (audit adversary) `Followed pack name through NAME.fullmatch/pack_dir, symlink and hidden-file checks, env/killpg, digest TOCTOU` → No traversal or fail-open path; low nits only [tree 5594a56bf914] (2026-11-18T23:40:25Z)
- (audit edge) `Read state paths, lock, atomic write, corrupt admitted.json, missing packs dir, odd folder names` → Layout-refused status and stray-folder abort fixed with tests; copy-failure path low, noted [tree 5594a56bf914] (2026-11-18T23:40:26Z)
- (audit operator) `Multiplied run cost per pack, checked 1800s budget cap and docs against code` → Docs match code, nothing enabled; progress output low nit [tree 5594a56bf914] (2026-11-18T23:40:26Z)
- (audit maintainer) `Read all tests for behaviours covered` → Missing status and stray-folder tests added; minor duplication noted [tree 5594a56bf914] (2026-11-18T23:40:27Z)
- (audit intent) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Read the diff against both criteria and the task title. Traced check_pack's refusal order and list_packs/cmd for status output. Confirmed the` → changes needed: criterion 1 is met in the check logic (start fails every fix check, reference 3x, do-nothing zero, hidden-file and symlink refusal, each refusal named). Status does not carry the refusal name for a layout-refused pack (shows 'changed'), and one stray folder aborts check-all. No unreq [tree 64d18a2fe0ca] (2026-11-19T16:53:36Z)
- (audit adversary) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Followed the pack name through NAME.fullmatch and pack_dir (../, slashes, case, newline all refused); load_pack symlink checks; hidden_fil` → ok with nits: no traversal or fail-open path found. Hidden check covers dot names at any depth and symlinks. A digest taken before the runs fails safe (status reads 'changed'). Checks run unconfined as the user, which is documented. Low: the process group is not killed after a normal exit, and FIFOs [tree 64d18a2fe0ca] (2026-11-19T16:53:36Z)
- (audit edge) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Read the state paths: c.state_dir, c.lock (makes the dir, 5 s timeout), write_atomic, _read_admitted tolerating corrupt or non-dict JSON. Check` → changed needed: layout-refused pack shown as 'changed' (examhard.py:334), non-NAME folder aborts check-all (:365), copy errors crash (:242). Corrupt admitted.json, a missing packs dir, no TTY, UTC timestamps (c.now) and state under FOREMAN_STATE are fine. [tree 64d18a2fe0ca] (2026-11-19T16:53:36Z)
- (audit operator) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Multiplied the cost: runs per pack = (F+K) start + 3(F+K) reference, up to 200 runs x 600 s, capped by BUDGET 1800 s per pack via min(timeo` → ok with nits: docs match the code; nothing installed or enabled; the 1800 s cap holds. Low: no progress output across a long multi-pack check. CHANGELOG is not touched here, consistent with the recent 'changelog lines after train' commit. [tree 64d18a2fe0ca] (2026-11-19T16:53:36Z)
- (audit maintainer) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: Read all 339 test lines for what fails without each behaviour. Looked for status coverage, real-runner coverage, and duplicated helpers (` → changes needed (minor): refusals are tested with a fake runner; the real runner has the admitted pack, a timeout kill, the output tail and a missing program, which is adequate. Missing tests: status for a layout-refused pack (would have caught the 'changed' bug), check-all with a stray folder, the c [tree 64d18a2fe0ca] (2026-11-19T16:53:37Z)
- (step 1) `python3 plugin/tests/run.py test_exam_hard_check` → ✗ exit 1 (never ran: no tests ran) · Ran 0 tests in 7.6s (1 jobs, 16 at a time; slowest: loader._FailedTest 0s; cpu 5.3 s) / FAILED (1 classes: unittest.loader._FailedTest) [ran] [tree f5cb23cff140] [world c30dcdb9a4] [rewound] (2026-11-21T21:41:49Z)
- (step 2) `python3 plugin/tests/run.py test_exam_hard_check` → exit 0 · Ran 32 tests in 255.1s (4 jobs, 16 at a time; slowest: Cli 3s, Runner 1s, Layout 0s; cpu 10.6 s; waited 244 s of 255 s wall for a slot (96%), 467 s summed over jobs) / OK [ran] [tree d04f96c56860] [world c30dcdb9a4] [rewound] (2026-11-21T21:49:06Z)
- (step 1) `python3 plugin/tests/run.py test_exam_hard_check -k Layout` → exit 0 · Ran 8 tests in 4.2s (1 jobs, 16 at a time; slowest: Layout 1s; cpu 1.6 s) / OK [ran] [tree d04f96c56860] [world c30dcdb9a4] [rewound] (2026-11-21T21:49:33Z)
- (step 1) `python3 plugin/tests/run.py test_exam_hard_check -k Gates` → exit 0 · Ran 14 tests in 3.3s (1 jobs, 16 at a time; slowest: Gates 0s; cpu 1.4 s) / OK [ran] [tree d04f96c56860] [world c30dcdb9a4] [rewound] (2026-11-21T21:49:38Z)
- (step 1) `python3 plugin/tests/run.py test_exam_hard_check` → exit 0 · Ran 0 tests in 6.3s (0 jobs, 14 at a time; slowest: ; cpu 4.1 s); 32 more green in the cache / OK [ran] [tree 11f06811f6af] [world c30dcdb9a4] (2026-12-02T01:43:41Z)
- (step 2) `python3 plugin/tests/run.py test_exam_hard_check` → exit 0 · Ran 0 tests in 6.4s (0 jobs, 14 at a time; slowest: ; cpu 4.1 s); 32 more green in the cache / OK [ran] [tree 11f06811f6af] [world c30dcdb9a4] (2026-12-02T01:43:49Z)
- (ac 1) `python3 plugin/tests/run.py test_exam_hard_check` → exit 0 · Ran 0 tests in 6.7s (0 jobs, 14 at a time; slowest: ; cpu 4.1 s); 32 more green in the cache / OK [ran] [tree 11f06811f6af] [world c30dcdb9a4] (2026-12-02T01:44:01Z)
- (ac 2) `python3 plugin/tests/run.py test_exam_hard_check` → exit 0 · Ran 0 tests in 6.0s (0 jobs, 14 at a time; slowest: ; cpu 4.1 s); 32 more green in the cache / OK [ran] [tree 11f06811f6af] [world c30dcdb9a4] (2026-12-02T01:44:09Z)
- (ac 1) `python3 plugin/tests/run.py test_exam_hard_check 2>&1 | grep -E "^(FAIL|ERROR):|Error|^Ran|^OK|^FAILED" | head -30` → exit 0 · Ran 33 tests in 28.6s (11 jobs, 14 at a time; slowest: Status.test_a_second_check_replaces_the_record_and_a_second_run_changes_nothing_else 3s, Status.test_status_lists_packs_and_their_admitted_state 3s, Status.test_the_state_lives_under_the_machine_local_state_not_the_repo 2s; cpu 11.7 s; waited 15 s of 29 s wall for a slot (52%), 80 s summed over jobs) / OK [ran] [tree cdbd20f82a7f] [world c30dcdb9a4] (2026-12-02T01:51:18Z)
- (ac 2) `python3 plugin/tests/run.py test_exam_hard_check 2>&1 | grep -E "^(FAIL|ERROR):|Error|^Ran|^OK|^FAILED" | head -30` → exit 0 · Ran 33 tests in 28.6s (11 jobs, 14 at a time; slowest: Status.test_a_second_check_replaces_the_record_and_a_second_run_changes_nothing_else 3s, Status.test_status_lists_packs_and_their_admitted_state 3s, Status.test_the_state_lives_under_the_machine_local_state_not_the_repo 2s; cpu 11.7 s; waited 15 s of 29 s wall for a slot (52%), 80 s summed over jobs) / OK [ran] [tree cdbd20f82a7f] [world c30dcdb9a4] (2026-12-02T01:51:18Z)
- (ac 1) `python3 plugin/tests/run.py test_exam_hard_check 2>&1 | grep -vE "^\s*$" | grep -E "^(FAIL|ERROR):|Error:|Assertion|^Ran|^OK|^FAILED|line [0-9]+, in test" | head -40` → ✗ exit 1 · Ran 40 tests in 82.8s (12 jobs, 14 at a time; slowest: Status.test_status_lists_packs_and_their_admitted_state 2s, Hardening 2s, Status.test_a_second_check_replaces_the_record_and_a_second_run_changes_nothing_else 1s; cpu 12.7 s; waited 74 s of 83 s wall for a slot (89%), 349 s summed over jobs; left free slots to others: a priority run 3 s of 83 s wall) / FAILED (1 classes: test_exam_hard_check.Hardening) [ran] [tree 54b1348bcd92] [world c30dcdb9a4] (2026-12-02T01:53:00Z)
- (ac 2) `python3 plugin/tests/run.py test_exam_hard_check 2>&1 | grep -vE "^\s*$" | grep -E "^(FAIL|ERROR):|Error:|Assertion|^Ran|^OK|^FAILED|line [0-9]+, in test" | head -40` → ✗ exit 1 · Ran 40 tests in 82.8s (12 jobs, 14 at a time; slowest: Status.test_status_lists_packs_and_their_admitted_state 2s, Hardening 2s, Status.test_a_second_check_replaces_the_record_and_a_second_run_changes_nothing_else 1s; cpu 12.7 s; waited 74 s of 83 s wall for a slot (89%), 349 s summed over jobs; left free slots to others: a priority run 3 s of 83 s wall) / FAILED (1 classes: test_exam_hard_check.Hardening) [ran] [tree 54b1348bcd92] [world c30dcdb9a4] (2026-12-02T01:53:00Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_exam_hard_check test_docs test_left_out test_rename_aliases test_rename_scan test_fast_equiv` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 143 s [ran] [tree 64dbda153986] [world c30dcdb9a4] (2026-12-02T02:14:13Z)
- (ac 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_exam_hard_check test_docs test_left_out test_rename_aliases test_rename_scan test_fast_equiv` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 143 s [ran] [tree 64dbda153986] [world c30dcdb9a4] (2026-12-02T02:14:13Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 590 python3 plugin/tests/run.py test_exam_hard_check test_rename_aliases test_docs test_left_out test_rename_scan` → exit 0 · Ran 237 tests in 311.3s (74 jobs, 14 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 15s, RenameScan.test_no_fm_only_command_regex 14s, Fences.test_a_panel_that_quits_or_hangs_never_passes 9s; cpu 71.9 s; waited 309 s of 311 s wall for a slot (99%), 3519 s summed over jobs; left free slots to others: a priority run 23 s of 311 s wall) / OK [ran] [tree ee369c9a70ab] [world c30dcdb9a4] (2026-12-02T02:27:59Z)
- (ac 2) `FOREMAN_NO_TEST_CACHE=1 timeout 590 python3 plugin/tests/run.py test_exam_hard_check test_rename_aliases test_docs test_left_out test_rename_scan` → exit 0 · Ran 237 tests in 311.3s (74 jobs, 14 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 15s, RenameScan.test_no_fm_only_command_regex 14s, Fences.test_a_panel_that_quits_or_hangs_never_passes 9s; cpu 71.9 s; waited 309 s of 311 s wall for a slot (99%), 3519 s summed over jobs; left free slots to others: a priority run 23 s of 311 s wall) / OK [ran] [tree ee369c9a70ab] [world c30dcdb9a4] (2026-12-02T02:27:59Z)
- (step 1) `python3 plugin/tests/run.py test_exam_hard_check` → exit 0 · Ran 40 tests in 18.9s (4 jobs, 14 at a time; slowest: Status 7s, Hardening 2s, Refuse 1s; cpu 11.9 s) / OK [ran] [tree ee369c9a70ab] [world c30dcdb9a4] (2026-12-02T02:28:43Z)
- (step 2) `python3 plugin/tests/run.py test_exam_hard_check` → exit 0 · Ran 0 tests in 5.7s (0 jobs, 14 at a time; slowest: ; cpu 4.2 s); 40 more green in the cache / OK [ran] [tree ee369c9a70ab] [world c30dcdb9a4] (2026-12-02T02:28:50Z)
- (ac 1) `python3 plugin/tests/run.py test_exam_hard_check` → exit 0 · Ran 0 tests in 5.9s (0 jobs, 14 at a time; slowest: ; cpu 4.3 s); 40 more green in the cache / OK [ran] [tree ee369c9a70ab] [world c30dcdb9a4] (2026-12-02T02:28:58Z)
- (ac 2) `python3 plugin/tests/run.py test_exam_hard_check` → exit 0 · Ran 0 tests in 6.3s (0 jobs, 14 at a time; slowest: ; cpu 4.4 s); 40 more green in the cache / OK [ran] [tree ee369c9a70ab] [world c30dcdb9a4] (2026-12-02T02:29:05Z)
- (ac 1) `python3 plugin/tests/run.py test_exam_hard_check` → exit 0 · Ran 42 tests in 21.4s (12 jobs, 14 at a time; slowest: Hardening 2s, Status.test_check_without_a_name_checks_every_pack_and_exits_1_if_any_is_refused 2s, Status.test_status_lists_packs_and_their_admitted_state 2s; cpu 13.1 s; waited 11 s of 21 s wall for a slot (50%), 73 s summed over jobs) / OK [ran] [tree 02d3e444ec2b] [world c30dcdb9a4] (2026-12-02T02:42:16Z)
- (ac 2) `python3 plugin/tests/run.py test_exam_hard_check` → exit 0 · Ran 0 tests in 6.6s (0 jobs, 14 at a time; slowest: ; cpu 4.2 s); 42 more green in the cache / OK [ran] [tree 02d3e444ec2b] [world c30dcdb9a4] (2026-12-02T02:42:25Z)
- (step 1) `python3 plugin/tests/run.py test_exam_hard_check` → exit 0 · Ran 0 tests in 6.9s (0 jobs, 14 at a time; slowest: ; cpu 4.2 s); 42 more green in the cache / OK [ran] [tree 02d3e444ec2b] [world c30dcdb9a4] (2026-12-02T02:42:33Z)
- (ac 1) `timeout 590 python3 plugin/tests/run.py test_exam_hard_check 2>&1 | tail -15` → exit 0 · Ran 0 tests in 6.9s (0 jobs, 14 at a time; slowest: ; cpu 4.2 s); 42 more green in the cache / OK [ran] [tree 02d3e444ec2b] [world c30dcdb9a4] (2026-12-02T02:42:35Z)
- (ac 2) `timeout 590 python3 plugin/tests/run.py test_exam_hard_check 2>&1 | tail -15` → exit 0 · Ran 0 tests in 6.9s (0 jobs, 14 at a time; slowest: ; cpu 4.2 s); 42 more green in the cache / OK [ran] [tree 02d3e444ec2b] [world c30dcdb9a4] (2026-12-02T02:42:35Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 590 python3 plugin/tests/run.py test_exam_hard_check 2>&1 | tail -8` → exit 0 · Ran 42 tests in 13.3s (12 jobs, 14 at a time; slowest: Hardening 2s, Status.test_status_lists_packs_and_their_admitted_state 2s, Status.test_a_second_check_replaces_the_record_and_a_second_run_changes_nothing_else 1s; cpu 6.7 s; waited 10 s of 13 s wall for a slot (75%), 63 s summed over jobs) / OK [ran] [tree 02d3e444ec2b] [world c30dcdb9a4] (2026-12-02T02:42:52Z)
- (ac 2) `FOREMAN_NO_TEST_CACHE=1 timeout 590 python3 plugin/tests/run.py test_exam_hard_check 2>&1 | tail -8` → exit 0 · Ran 42 tests in 13.3s (12 jobs, 14 at a time; slowest: Hardening 2s, Status.test_status_lists_packs_and_their_admitted_state 2s, Status.test_a_second_check_replaces_the_record_and_a_second_run_changes_nothing_else 1s; cpu 6.7 s; waited 10 s of 13 s wall for a slot (75%), 63 s summed over jobs) / OK [ran] [tree 02d3e444ec2b] [world c30dcdb9a4] (2026-12-02T02:42:52Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_exam_hard_check` → exit 0 · Ran 42 tests in 24.2s (12 jobs, 14 at a time; slowest: Hardening 3s, Status.test_a_second_check_replaces_the_record_and_a_second_run_changes_nothing_else 2s, Status.test_status_lists_packs_and_their_admitted_state 2s; cpu 7.0 s; waited 20 s of 24 s wall for a slot (83%), 119 s summed over jobs) / OK [ran] [tree 02d3e444ec2b] [world c30dcdb9a4] (2026-12-02T02:43:26Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_exam_hard_check` → exit 0 · Ran 42 tests in 125.5s (12 jobs, 14 at a time; slowest: Hardening 2s, Status.test_status_lists_packs_and_their_admitted_state 2s, Status.test_a_pack_changed_after_its_check_is_no_longer_admitted 1s; cpu 8.4 s; waited 122 s of 125 s wall for a slot (97%), 751 s summed over jobs) / OK [ran] [tree 02d3e444ec2b] [world c30dcdb9a4] (2026-12-02T02:45:36Z)
- (ac 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_exam_hard_check` → exit 0 · Ran 42 tests in 20.6s (12 jobs, 14 at a time; slowest: Status.test_status_lists_packs_and_their_admitted_state 1s, Hardening 1s, Status.test_a_second_check_replaces_the_record_and_a_second_run_changes_nothing_else 1s; cpu 6.8 s; waited 17 s of 21 s wall for a slot (83%), 124 s summed over jobs) / OK [ran] [tree 02d3e444ec2b] [world c30dcdb9a4] (2026-12-02T02:45:58Z)
- (step 1) `python3 plugin/tests/run.py test_draft_verify` → exit 0 · Ran 0 tests in 3.7s (0 jobs, 14 at a time; slowest: ; cpu 2.1 s); 7 more green in the cache / OK [ran] [tree 02d3e444ec2b] [world c30dcdb9a4] (2026-12-02T02:46:04Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 590 python3 plugin/tests/run.py test_exam_hard_check 2>&1 | tail -30` → ✗ exit 1 · Ran 44 tests in 38.7s (4 jobs, 14 at a time; slowest: Hardening 6s, Status 5s, Refuse 1s; cpu 5.8 s; waited 24 s of 39 s wall for a slot (62%), 84 s summed over jobs) / FAILED (1 classes: test_exam_hard_check.Hardening) [ran] [tree cf31c609232f] [world c30dcdb9a4] (2026-12-02T02:51:27Z)
- (ac 2) `FOREMAN_NO_TEST_CACHE=1 timeout 590 python3 plugin/tests/run.py test_exam_hard_check 2>&1 | tail -30` → ✗ exit 1 · Ran 44 tests in 38.7s (4 jobs, 14 at a time; slowest: Hardening 6s, Status 5s, Refuse 1s; cpu 5.8 s; waited 24 s of 39 s wall for a slot (62%), 84 s summed over jobs) / FAILED (1 classes: test_exam_hard_check.Hardening) [ran] [tree cf31c609232f] [world c30dcdb9a4] (2026-12-02T02:51:27Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 590 python3 plugin/tests/run.py test_exam_hard_check 2>&1 | tail -12` → exit 0 · Ran 44 tests in 154.3s (22 jobs, 14 at a time; slowest: Status.test_status_lists_packs_and_their_admitted_state 1s, Hardening.test_an_unreadable_record_is_moved_aside_and_the_new_record_is_written 1s, Status.test_a_second_check_replaces_the_record_and_a_second_run_changes_nothing_else 1s; cpu 13.8 s; waited 152 s of 154 s wall for a slot (99%), 1558 s summed over jobs; left free slots to others: a priority run 4 s of 154 s wall) / OK [ran] [tree 63e93173ff71] [world c30dcdb9a4] (2026-12-02T02:54:15Z)
- (ac 2) `FOREMAN_NO_TEST_CACHE=1 timeout 590 python3 plugin/tests/run.py test_exam_hard_check 2>&1 | tail -12` → exit 0 · Ran 44 tests in 154.3s (22 jobs, 14 at a time; slowest: Status.test_status_lists_packs_and_their_admitted_state 1s, Hardening.test_an_unreadable_record_is_moved_aside_and_the_new_record_is_written 1s, Status.test_a_second_check_replaces_the_record_and_a_second_run_changes_nothing_else 1s; cpu 13.8 s; waited 152 s of 154 s wall for a slot (99%), 1558 s summed over jobs; left free slots to others: a priority run 4 s of 154 s wall) / OK [ran] [tree 63e93173ff71] [world c30dcdb9a4] (2026-12-02T02:54:15Z)
- (audit intent) `fm-reviewer pass, then fixes test-first` → round 3: over-cap digest fixed: check_pack refuses a pack with no digest as size (test_a_pack_over_the_total_cap_is_refused_as_size_and_never_admitted) [tree 63e93173ff71] (2026-12-02T02:54:45Z)
- (audit adversary) `fm-reviewer pass, then fixes test-first` → round 3: setsid escape captured as T-9865; unconfined checks decided as the user's trust (decision in T-5054); raw killpg now c.killsafe.killpg with started() registration (test_the_real_runner_kills_a_child_the_check_backgrounds); reads capped at MAX_META (test_an_oversized_request_or_manifest_is_refused_as_layout_not_read_whole); output sink growth captured as T-9866; admitted.json unsigned left for T-4419 [tree 63e93173ff71] (2026-12-02T02:54:46Z)
- (audit edge) `fm-reviewer pass, then fixes test-first` → round 3: no further edge faults found; the two round-3 items above are the only ones [tree 63e93173ff71] (2026-12-02T02:54:47Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_exam_hard_check` → exit 0 · Ran 44 tests in 26.1s (4 jobs, 14 at a time; slowest: Status 6s, Hardening 2s, Refuse 1s; cpu 5.5 s; waited 20 s of 26 s wall for a slot (77%), 56 s summed over jobs) / OK [ran] [tree 63e93173ff71] [world c30dcdb9a4] (2026-12-02T02:55:17Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_exam_hard_check` → exit 0 · Ran 44 tests in 23.8s (12 jobs, 14 at a time; slowest: Status.test_status_lists_packs_and_their_admitted_state 2s, Status.test_a_second_check_replaces_the_record_and_a_second_run_changes_nothing_else 1s, Hardening 1s; cpu 7.3 s; waited 20 s of 24 s wall for a slot (85%), 241 s summed over jobs) / OK [ran] [tree 63e93173ff71] [world c30dcdb9a4] (2026-12-02T02:55:43Z)
- (ac 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_exam_hard_check` → ✗ exit 1 · Ran 44 tests in 20.7s (12 jobs, 14 at a time; slowest: Hardening 1s, Status.test_status_lists_packs_and_their_admitted_state 1s, Status.test_a_second_check_replaces_the_record_and_a_second_run_changes_nothing_else 1s; cpu 7.3 s; waited 18 s of 21 s wall for a slot (88%), 160 s summed over jobs) / FAILED (1 classes: test_exam_hard_check.Hardening) [ran] [tree 63e93173ff71] [world c30dcdb9a4] (2026-12-02T02:56:05Z)
- (ac 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_exam_hard_check` → exit 0 · Ran 44 tests in 7.8s (4 jobs, 14 at a time; slowest: Status 5s, Hardening 1s, Refuse 1s; cpu 5.2 s) / OK [ran] [tree 63e93173ff71] [world c30dcdb9a4] (2026-12-02T02:58:01Z)
- (ac 1) `python3 plugin/tests/run.py test_exam_hard_check` → exit 0 · Ran 44 tests in 35.0s (4 jobs, 14 at a time; slowest: Status 7s, Hardening 2s, Refuse 1s; cpu 12.2 s; waited 20 s of 35 s wall for a slot (57%), 80 s summed over jobs) / OK [ran] [tree 63e93173ff71] [world c30dcdb9a4] (2026-12-02T02:59:31Z)
- (ac 2) `python3 plugin/tests/run.py test_exam_hard_check` → exit 0 · Ran 44 tests in 35.0s (4 jobs, 14 at a time; slowest: Status 7s, Hardening 2s, Refuse 1s; cpu 12.2 s; waited 20 s of 35 s wall for a slot (57%), 80 s summed over jobs) / OK [ran] [tree 63e93173ff71] [world c30dcdb9a4] (2026-12-02T02:59:31Z)
- (audit intent) `intent, adversary, edge: fm-reviewer round 3 (run_session review brief); fixes test-first: over-cap pack refused as size, reads capped at MAX_META, raw killpg replaced by the guarded killsafe.killpg with started() registration; setsid escape T-9865 and output sink T-9866 captured; unconfined checks decided (decision in T-5054); test_exam_hard_check 44 tests OK uncached` → over-cap digest refused as size; the status check cannot show admitted for an unhashed pack [tree 63e93173ff71] (2026-12-02T02:59:31Z)
- (audit adversary) `intent, adversary, edge: fm-reviewer round 3 (run_session review brief); fixes test-first: over-cap pack refused as size, reads capped at MAX_META, raw killpg replaced by the guarded killsafe.killpg with started() registration; setsid escape T-9865 and output sink T-9866 captured; unconfined checks decided (decision in T-5054); test_exam_hard_check 44 tests OK uncached` → setsid escape and output sink captured as T-9865 and T-9866; unconfined checks decided as user trust; reads capped; guarded killpg [tree 63e93173ff71] (2026-12-02T02:59:31Z)
- (audit edge) `intent, adversary, edge: fm-reviewer round 3 (run_session review brief); fixes test-first: over-cap pack refused as size, reads capped at MAX_META, raw killpg replaced by the guarded killsafe.killpg with started() registration; setsid escape T-9865 and output sink T-9866 captured; unconfined checks decided (decision in T-5054); test_exam_hard_check 44 tests OK uncached` → no further faults; the flaky Hardening run under load was not reproduced in 3 isolated runs [tree 63e93173ff71] (2026-12-02T02:59:31Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree ea63b95f1bfb] (2026-12-02T03:03:59Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ea63b95f1bfb] (2026-12-02T03:04:00Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 1170c15e0d02] (2026-12-02T03:06:28Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 1170c15e0d02] (2026-12-02T03:06:29Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 1170c15e0d02] (2026-12-02T03:06:29Z)
- (ac 1) `python3 plugin/tests/run.py test_exam_hard_check` → exit 0 · Ran 45 tests in 39.4s (12 jobs, 14 at a time; slowest: Hardening 2s, Status.test_status_lists_packs_and_their_admitted_state 2s, Status.test_check_without_a_name_checks_every_pack_and_exits_1_if_any_is_refused 2s; cpu 19.3 s; waited 20 s of 39 s wall for a slot (51%), 211 s summed over jobs) / OK [ran] [tree 1170c15e0d026e553ae3df3be0ea457d54dbe425] [world c30dcdb9a4] (2026-12-02T03:39:48Z)
- (ac 2) `python3 plugin/tests/run.py test_exam_hard_check` → exit 0 · Ran 0 tests in 6.3s (0 jobs, 14 at a time; slowest: ; cpu 4.3 s); 45 more green in the cache / OK [ran] [tree 1170c15e0d026e553ae3df3be0ea457d54dbe425] [world c30dcdb9a4] (2026-12-02T03:39:48Z)
## Log
- 2026-11-18T23:12:19Z created
- 2026-11-18T23:12:29Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_exam_hard_check`
- 2026-11-18T23:12:30Z criterion 2 verify: `placeholder` → `python3 plugin/tests/run.py test_exam_hard_check`
- 2026-11-18T23:12:38Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5054.builder.md
- 2026-11-18T23:13:07Z focused
- 2026-11-18T23:13:07Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-18T23:35:15Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T16:53:37Z check started on be20b6ad8 (pid 1035956, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5054.log)
- 2026-11-19T16:53:37Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T20:09:56Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T21:22:33Z land: parked: takes docs/map/files-lib-4.md (91461 bytes) over its 90000-byte cap with the lanes merged before it: move its map line to a docs/map file with room (sampo selfcheck names them)
- 2026-11-21T21:35:12Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/wf_44b1bc10-aac-38 removed, work kept on worktree-wf_44b1bc10-aac-38 — recovery 1 of 2: red after merge
- 2026-11-21T21:35:14Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5054.builder.md
- 2026-11-21T21:36:41Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a41b04013150c6e21: its start point is now this checkout's (was fdf50b3b0); work done in the other is not in this diff
- 2026-11-21T21:36:41Z focused
- 2026-11-22T01:20:30Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a41b04013150c6e21 removed, work kept on worktree-agent-a41b04013150c6e21 — recovery 2 of 2: process ended with work uncommitted
- 2026-12-01T03:34:05Z planning pass: scope plugin/lib/sampo/examgrade.py, plugin/tests/test_exam_hard_grade.py
- 2026-12-02T01:41:47Z lane: ~/.claude/foreman.lanes/T-5054 on foreman/T-5054
- 2026-12-02T01:41:48Z focused
- 2026-12-02T01:42:04Z rewind: the working files (tree fce5fd5747e6) are back to before the proof of step(s) 1, 2: reopened, their proofs kept as rewound
- 2026-12-02T01:42:14Z focused
- 2026-12-02T01:53:37Z scope: docs/map/files-lib-4.md, MASTER.md, plugin/lib/fmexamhard.py, cli.py wire and the test file are this task's own new module and its map entries (the planning scope named only examgrade)
- 2026-12-02T02:35:34Z scope: MASTER.md line 308 and docs/map/files-lib-4.md (T-5054 entries only) for the round-2 review
- 2026-12-02T02:58:05Z scope: plugin/lib/sampo/examhard.py and plugin/tests/test_exam_hard_check.py are this task's own new module and test file (the scope hook named other exam files; none of them was edited)
- 2026-12-02T02:58:32Z follow-ups settled: f-a9540bc5 dropped
- 2026-12-02T03:00:10Z done
- 2026-12-02T03:00:27Z committed d589bc6d68 (3 files)
- 2026-12-02T03:38:58Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T05:05:17Z land: parked: its change lands in plugin/lib/sampo/cli.py::_build_parser (task T-6843 (session 869ae8e6)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T14:59:48Z merged foreman/T-5054 in merge train
- 2026-12-02T15:00:52Z lane removed: ~/.claude/foreman.lanes/T-5054
## Follow-ups captured
- [dropped: filed as T-9865 (the setsid escape) with its test; this entry was the same item before --new] FIX: exam hard check: a check that backgrounds a child with setsid escapes the process-group kill and keeps running as the user (up to 6 per check); needs a per-run env marker scan or a systemd-run scope, with a test (f-a9540bc5 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-5055 [FEATURE M, planned, 2 steps] Exam hard tier: grade with partial credit, broken keeps, false done, instruments used (slice of T-4419)
- T-5006 [FEATURE M, planned, 3 steps] Yardstick core: per-kind pass and the local-vs-Claude gap from bench rows (slice of T-4314)
- T-5012 [FEATURE M, active, 2 steps] Steward core: a tiny CPU classifier for task type and tier that works on a new project at once (slice of T-4315)
- decision 2026-11-11: [costly] The hard exam's packs are written by Opus sessions (three at a time) and measured on Fable alone and with Sampo: a problem that is hard for…
## Close fields
CHANGELOG: `sampo exam hard check|status` admits an exam hard-tier pack only when its start tree fails every fix check, its reference passes each check 3 times, doing nothing scores zero and the start tree holds no hidden file, naming each refusal's check, and lists packs and their admitted state from machine-local state (T-5054)
TITLE: Exam hard tier: pack format and the sampo exam hard check/status validator (T-5054)
LESSON: A validator that gates what a model may be measured on should refuse by named check, skip running any tree it has already found leaky, and tie its recorded verdict to a digest of the files so an edited pack stops reading as admitted.
NUMBERS: none: a new validator with no prior baseline; 30 tests added
DOCS: MASTER.md bullet, docs/map/files-lib-4.md line (fmexamhard), `sampo exam` help text for the hard action
## Preflight
Changed in scope since this was planned (2026-11-18): plugin/lib/sampo/examgrade.py, plugin/tests/test_exam_hard_grade.py; re-ground the plan against them before editing
## Measurements
none: a new validator with no prior baseline; 30 tests added
## Lessons
- killsafe guards only the Popen records made after it is imported: register a child started before the import with killsafe.started(proc) before any guarded kill
## Files touched
- MASTER.md
- docs/map/files-lib-4.md
- plugin/lib/fmexamhard.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/examhard.py
- plugin/lib/sampo/louhi.py
- plugin/tests/test_exam_hard_check.py
