---
id: T-5094
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: [plugin/tests/helpers.py, plugin/lib/sampo/recall.py, plugin/lib/sampo/lib.py, plugin/tests/test_focus_reads.py, plugin/tests/test_playbook_machinery.py, plugin/tests/test_memory.py]
depends_on: [T-4288]
source: user
created: 2026-11-19T06:10:26Z
updated: 2026-11-25T17:42:21Z
parent: T-4309
big_key: b3
big_sig: 7c827a33
harness_plan: big
review_freed: 2026-11-22T17:00:28Z
builder_model: haiku
lane_branch: foreman/T-5094
base: cdcc089b6bfbe1c8532cb8d4444e5b1ac3509349
base_tree: e835a3e9e4fd92ddb3a70a76b16b962169b9fa0d
predict_minutes: 27
predict_attempts: 1
plan0_at: 2026-11-25T15:20:07Z
plan0_scope: [plugin/tests/helpers.py, plugin/lib/sampo/recall.py, plugin/lib/sampo/lib.py, plugin/tests/test_focus_reads.py]
review_tree: b8f282f6ec19
changes_asked: a90ec77c13b3a6a9d
changes_asked_at: 2026-11-25T15:36:25Z
changes_asked_tree: b8f282f6ec19
recoveries: [run_unfinished@2026-11-25T16:37:01Z]
ptier: small
ptier_why: claimed S
verified: strong
unproven: [perf-typed]
---
# Focus playbook and card notes are no input of a class that does not test them
## Raw request
> Child b3 of T-4309 (Tests cost what changed): Focus playbook and card notes are no input of a class that does not test them
## Interpretation
T-4309's Design, the interfaces this child touches:
- note: existing (in flight, lanes): T-4288 tests stop stating the package for the covered note, the sampo.stamp audit event, sampo check --affected --why and the newest-record rule (cli.py, map.py, recall.py, helpers.py, runcover.py); T-5046 a refused ship full run names failing tests from its record (release._red_tests, built); T-5047 the train base probe and lane probe name failing tests from their record (train._first_failures, being built); T-4862 a lane check retry keeps the first try log; T-4986 a train bisection finds every culprit in one round (built, not merged: it reworks train._blame and the bisection in train._run, which c4 also edits).
- note: review 2026-11-19: a focus stats every playbook file through recall._books (recall.py, the kept playbook index for recall), not through playbooks.py; b3 owns recall.py.
- note: external tasks each child waits on (no field for them in a block, so said here and in its first step): c1 on T-5046 and T-5047; c3 on T-5046; c4 on T-5047 and T-4986; a1, b1, b2, b3 and b5 on T-4288 (it edits run.py, runcover.py, cli.py, map.py, recall.py and helpers.py).
## Assumptions (confidence)
## Acceptance criteria
- [x] under the test environment default switch, task new --focus and focus stat no playbook file (recall._books, the kept playbook index) and read no library card; the modules that test recall, playbooks and cards turn it back on and still see them — verify with `python3 plugin/tests/run.py test_focus_reads`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] once T-4288 has landed, a switch read first in recall._books and in any card lookup the focus path calls, as FOREMAN_NO_COVERED is for the covered note, set in SampoTestCase.setUp beside it and restored with the other switches
2. [x] measure the playbook files the recorded classes hold whole (sampo check --affected --why broad) before and after
## Resume here
<!-- auto -->
- 2026-11-25T15:35:46Z steps 2/2 done
- git: foreman/T-5094; 6 uncommitted: plugin/lib/sampo/recall.py, plugin/tests/helpers.py, plugin/tests/test_memory.py, plugin/tests/test_playbook_machinery.py, plugin/tests/test_recall.py, plugin/tests/test_focus_reads.py
- touched since last checkpoint: plugin/tests/test_memory.py, plugin/tests/test_playbook_machinery.py
## Docs impact
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_focus_reads 2>&1 | tail -60` → ✗ exit 1 · Ran 5 tests in 18.1s (2 jobs, 16 at a time; slowest: FocusReads 1s, BookCardsSwitch 1s; cpu 7.0 s) / FAILED (2 classes: test_focus_reads.BookCardsSwitch, test_focus_reads.FocusReads) [ran] [tree d77890f607b7] [world c30dcdb9a4] (2026-11-25T15:21:24Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_focus_reads 2>&1 | tail -40` → exit 0 · Ran 5 tests in 20.0s (2 jobs, 16 at a time; slowest: FocusReads 1s, BookCardsSwitch 0s; cpu 18.3 s) / OK [ran] [tree d914fcdc81f1] [world c30dcdb9a4] (2026-11-25T15:23:41Z)
- (step 1) `timeout 600 python3 plugin/tests/run.py test_focus_reads 2>&1 | tail -40` → exit 0 · Ran 5 tests in 20.0s (2 jobs, 16 at a time; slowest: FocusReads 1s, BookCardsSwitch 0s; cpu 18.3 s) / OK [ran] [tree d914fcdc81f1] [world c30dcdb9a4] (2026-11-25T15:23:41Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 500 python3 plugin/tests/run.py test_playbook_machinery test_memory test_focus_reads 2>&1 | grep -E "^FAIL|^ERROR|^Ran|^OK|FAILED|failed class" | head -20` → exit 0 · Ran 41 tests in 8.4s (17 jobs, 16 at a time; slowest: Load 3s, Memory.test_lesson_notes_never_repeat_what_this_session_already_knows 2s, Memory.test_editing_a_file_a_finished_task_left_a_lesson_about_says_it_once 1s; cpu 10.5 s; waited 7 s of 8 s wall for a slot (78%), 58 s summed over jobs; left free slots to others: a priority run 3 s of 8 s wall) / OK [ran] [tree b8f282f6ec19] [world c30dcdb9a4] (2026-11-25T15:32:27Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 timeout 500 python3 plugin/tests/run.py test_playbook_machinery test_memory test_focus_reads 2>&1 | grep -E "^FAIL|^ERROR|^Ran|^OK|FAILED|failed class" | head -20` → exit 0 · Ran 41 tests in 8.4s (17 jobs, 16 at a time; slowest: Load 3s, Memory.test_lesson_notes_never_repeat_what_this_session_already_knows 2s, Memory.test_editing_a_file_a_finished_task_left_a_lesson_about_says_it_once 1s; cpu 10.5 s; waited 7 s of 8 s wall for a slot (78%), 58 s summed over jobs; left free slots to others: a priority run 3 s of 8 s wall) / OK [ran] [tree b8f282f6ec19] [world c30dcdb9a4] (2026-11-25T15:32:27Z)
- (ac 1) `python3 plugin/tests/run.py test_focus_reads` → exit 0 · Ran 1 tests in 17.6s (1 jobs, 16 at a time; slowest: FocusReads 1s; cpu 16.4 s); 4 more green in the cache / OK [ran] [tree b8f282f6ec19] [world c30dcdb9a4] (2026-11-25T15:32:51Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 500 python3 plugin/tests/run.py test_focus_reads test_memory test_playbook_machinery 2>&1 | grep -E "^FAIL|^ERROR|^Ran|^OK|FAILED|failed class" | head -10` → exit 0 · Ran 41 tests in 13.8s (9 jobs, 16 at a time; slowest: Memory 6s, Load 3s, Verbs 1s; cpu 10.4 s; waited 6 s of 14 s wall for a slot (47%), 30 s summed over jobs) / OK [ran] [tree 19b8417fc376] [world c30dcdb9a4] (2026-11-25T15:37:07Z)
- (audit intent) `sampo:fm-reviewer (haiku), intent lens` → 5 findings: helpers comment claimed cards gated (fixed: now says the switch gates playbooks only, test_focus_reads fails if a card is read); CLEAN route hunk out of scope (kept: red before this task, route returns INDEX.md; decision logged, follow-up T-6428); files =[ spacing (fixed); NO_ name inverted (kept, constant comment documents it); skip without cover_python (kept: recorder present here, test ran) [tree 19b8417fc376] (2026-11-25T15:37:38Z)
- (audit adversary) `sampo:fm-reviewer (haiku), adversary lens` → no findings: switch honoured only under FOREMAN_SLOT, advisory notes only, no subprocess, path, hook or auth surface changed [tree 19b8417fc376] (2026-11-25T15:37:39Z)
- (audit self) `main thread, S checklist, five lenses on the diff (git diff + test_focus_reads)` → 0 findings: intent: focus reads no playbook or card, switch on by default in tests only; adversary: switch honoured only under the FOREMAN_SLOT runner marker, notes advisory, no subprocess/path/auth change; edge: env read only, unset means notes on, no state touched; operator: no install/docs/default change, a focus reads 0 of 121 playbook files (was all); maintainer: tripwire + BookCardsSwitch tests fail without the change, modules that test notes opt in explicitly [tree 19b8417fc376] (2026-11-25T16:38:36Z)
- `python3 plugin/tests/run.py test_focus_reads test_memory test_playbook_machinery test_recall` → exit 0 · Ran 1 tests in 15.2s (1 jobs, 16 at a time; slowest: ExamGen 1s; cpu 13.4 s); 76 more green in the cache / OK [ran] [tree 19b8417fc376] [world c30dcdb9a4] (2026-11-25T16:39:23Z)
- (audit self) `self (S checklist, five lenses, main thread); tests green: 77 run, OK` → no findings [tree 19b8417fc376] (2026-11-25T16:39:23Z)
- `python3 plugin/tests/run.py test_focus_reads test_memory test_playbook_machinery test_recall` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T16:39:23Z [ran] [tree 19b8417fc376] [world c30dcdb9a4] (2026-11-25T16:44:21Z)
- (audit self) `self (S checklist, five lenses, main thread); tests green: 77 run OK; plus 12 recall-dependent modules: 414 run OK` → no findings [tree 19b8417fc376] (2026-11-25T16:44:21Z)
## Log
- 2026-11-19T06:10:26Z created
- 2026-11-19T06:18:03Z set depends_on=['T-4288']
- 2026-11-19T13:02:36Z blocked: can't brief now: the load gate refuses new lanes (load ~40 on 16 CPUs while train 7's land closes tasks and conflict lanes rerun tests) and 100 lanes wait to land; brief with T-5093 once trains land the backlog and the load is under 24
- 2026-11-22T17:00:41Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 98%)
- 2026-11-25T15:19:57Z lane: ~/.claude/foreman.lanes/T-5094 on foreman/T-5094
- 2026-11-25T15:20:07Z focused
- 2026-11-25T15:20:07Z predicted from its closes: 27 min, 1 attempt(s)
- 2026-11-25T15:20:13Z focused
- 2026-11-25T15:31:19Z set scope=['plugin/tests/helpers.py', 'plugin/lib/sampo/recall.py', 'plugin/lib/sampo/lib.py', 'plugin/tests/test_focus_reads.py', 'plugin/tests/test_playbook_machinery.py', 'plugin/tests/test_memory.py']
- 2026-11-25T15:31:19Z scope widened (decision): test_playbook_machinery.py and test_memory.py turn FOREMAN_NO_BOOK_CARDS back on in the two tests that read playbook notes; the tests' default now hides them (T-5094 criterion), so these modules must opt in
- 2026-11-25T16:38:58Z scope: plugin/tests/test_zz_probe_t5094.py is a transient file Sampo's own affected-test probe writes and removes (not a change by this task); it is absent from the tree
- 2026-11-25T16:44:34Z affected tests waived: worker lane: the affected set is 100% because helpers.py is a hub; the full gate runs when sampo run merges this lane. Ran the directly changed modules (77 OK) and the 12 recall-dependent modules (414
- 2026-11-25T16:44:40Z done
- 2026-11-25T16:44:47Z committed 61093ad45 (7 files)
- 2026-11-25T17:42:21Z lane removed: ~/.claude/foreman.lanes/T-5094 (branch foreman/T-5094 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5100 [PERFORMANCE S, planned, 1 steps] A changed line of the parser selects the tests of its verb
- T-5101 [PERFORMANCE M, planned, 2 steps] A non-hub module linked tests narrow by changed function too
- T-5102 [FEATURE S, planned, 2 steps] The close linked tests name failing tests from their first run record
- decision 2026-11-19: T-5365: a train's confirm after a lane is left out reruns only the red names (and flaky ones) and the other gates whole, no longer every test the le…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_moons_ground.py, plugin/tests/test_recall.py
## Preflight
Changed in scope since this was planned (2026-11-19): plugin/lib/sampo/recall.py, plugin/tests/helpers.py; re-ground the plan against them before editing
## Measurements
playbook files read per focus: 121 → 0 (test_focus_reads tripwire); recall CLI wall time 1.1–2.6 s → 1.1–1.3 s over 3 runs each (within noise)
## Files touched
- plugin/tests/test_focus_reads.py
- plugin/tests/test_zz_probe_t5094.py
- plugin/lib/sampo/recall.py
- plugin/tests/helpers.py
- plugin/tests/test_recall.py
- plugin/tests/test_playbook_machinery.py
- plugin/tests/test_memory.py
