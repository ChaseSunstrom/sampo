---
id: T-7913
type: FIX
tier: M
status: active
priority: urgent
scope: [plugin/lib/sampo/triggers.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/foldcheck.py, plugin/lib/sampo/place.py, plugin/tests/test_discovered_fold.py, plugin/tests/test_place.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-29T07:51:57Z
updated: 2026-12-04T00:22:21Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_discovered_fold.py -q, python3 -m pytest plugin/tests/test_fold_check.py -q]
lane_branch: worktree-wf_26d65610-899-96
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-29T22:57:54Z
plan0_scope: [plugin/lib/sampo/foldcheck.py, plugin/lib/sampo/cli.py, plugin/tests/test_discovered_fold.py]
builder_model: haiku
review_tree: 254aa54923af
changes_asked: a25321f9c3f6ad969
changes_asked_at: 2026-11-29T23:17:39Z
changes_asked_tree: f2919163474f
ptier: normal
ptier_why: claimed M; 6 files; 119 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/place.py, plugin/lib/sampo/triggers.py
verified: strong
reviewed_tip: 5fb18ad9786597f3c60391d453565c20004f5b49
accepted_tip: 5fb18ad9786597f3c60391d453565c20004f5b49
accepted_at: 1796343741.1
pilot_outcome: accepted
pilot_reason: 
run_kept: ~/.claude/foreman.lanes/T-7913
pilot_for: tip:c7c26c53489baa44a77ff64438fa863abc369ed2
pilot_done_for: tip:c7c26c53489baa44a77ff64438fa863abc369ed2
pilot_done_tip: c7c26c53489baa44a77ff64438fa863abc369ed2
pilot_done_at: 2026-11-30T21:43:43Z
resume_why: the land parked the lane: red_after_merge
parked_tip: c7c26c53489baa44a77ff64438fa863abc369ed2
parked_for: T-9769
builder: 2026-12-03T05:30:18Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-96
base_note: Calibration: this plan states Choice 60% where FIX M closes (506) held on the first finish 91% of the time: 31 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
lane_started: 2026-12-03T06:51:17Z
pilot_kind: resolve
pilot_started: 1796283542
resolves: [uncommitted@2026-12-03T07:30:04Z, uncommitted@2026-12-03T07:39:04Z]
resolve_causes: [unmerged, unmerged]
resolve_reported: cap
---
# fm capture folds unrelated defects into any open task sharing one file name in scope, where they wait unworked
## Raw request
> fm capture folds unrelated defects into any open task sharing one file name in scope, where they wait unworked
## Interpretation
Reading 1: a capture should fold into an open task only when the new defect shares a subject with it (words in the title or criteria), not merely a file name in scope, and --new should always file a new task. Reading 2: a shared scope file is a valid fold signal when combined with weak subject overlap, and the only bug is that --new is ignored. Reading 1 holds. The brief says folding must not happen 'on a shared file name alone', and the reproduction shows unrelated follow-ups folded into T-5290 even with --new, so both the fold rule and the --new bypass are defects.
## Assumptions (confidence)
## Acceptance criteria
- [x] a capture folds into a task only when its title or criteria share a subject word with the capture, not on a shared file name alone; --new never folds or appends a discovered item — verify with `python3 plugin/tests/run.py test_discovered_fold`
## Non-goals
## Approach (options → choice → why)
1. use what exists: reuse the existing title and criteria text fields to extract subject words, require an overlap before folding, and route every fold path through that one check, which --new bypasses. fails if: no shared tokenizer exists and the gate compares raw strings, so it passes too much or too little. 2. new matcher: write a fresh similarity score over title, criteria and scope, with a tuned threshold. likely outcome: the threshold is guesswork, test_capture fixtures may pass while real captures still fold. 3. do less: fix only the --new bypass and leave the scope-file fold in place. likely outcome: unrelated defects still fold into T-5290, so the 'not on a shared file name alone' clause fails. Choice 1 (60%): reusing the existing text fields keeps the change small, and one gate that --new skips covers both the fold rule and the bypass. I have not read the code, so this confidence is an estimate.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_audit.py, plugin/lib/sampo/core.py, plugin/tests/test_lanes.py, plugin/lib/sampo/train.py; past FIXes T-6188, T-6677, T-6896, T-7297, T-7702.
## Execution prompt
## Steps
1. [x] Reproduce: T-5290 (redaction; scope cli.py, cost.py) holds 8 open follow-ups on conflict markers, task_base diffs, the pilot's review files and leases; a capture with --new still appended to it at 01:49 2026-11-29
2. [x] Require a subject match (title/criteria words, not only a scope file) to fold, honour --new on every fold path, and refile T-5290's 7 unrelated follow-ups as tasks
## Resume here
<!-- auto -->
- 2026-11-29T23:16:57Z step 1/2: Reproduce: T-5290 (redaction; scope cli.py, cost.py) holds 8 open follow-ups on conflict markers, task_base diffs, the pilot's review files and leases; a capture with --new still appended to it at 01:49 2026-11-29
- git: foreman/T-7913; 6 uncommitted: CHANGELOG.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/place.py, plugin/lib/sampo/triggers.py, plugin/tests/test_discovered_fold.py, plugin/tests/test_place.py
## Docs impact
CHANGELOG.md bullet and the --new help text updated; no other doc describes the fold rule
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_discovered_fold` → ✗ exit 1 · Ran 43 tests in 18.8s (43 jobs, 16 at a time; slowest: Fold.test_a_hosts_follow_ups_must_each_be_settled_before_it_closes 1s, Fold.test_every_way_a_host_is_closed_unread_files_its_items_as_captures 1s, Fold.test_the_state_line_counts_what_was_folded_appended_and_held_today 1s; cpu 25.3 s; waited 5 s of 19 s wall for a slot (29%), 59 s summed over jobs) / FAILED (2 classes: test_discovered_fold.Fold.test_an_unrelated_defect_naming_a_file_in_an_open_tasks_scope_files_as_its_own_task, test_discovered_fold.Fold.test_new_files_a_task_for_an_item_about_the_open_task_it_would_fold_into) [ran] [tree 9b24cd9fb24f] [world c30dcdb9a4] (2026-11-29T23:00:47Z)
- (step 2) `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · Ran 0 tests in 13.0s (0 jobs, 16 at a time; slowest: ; cpu 12.1 s); 43 more green in the cache / OK [ran] [tree 1fe710e9bc8d] [world c30dcdb9a4] (2026-11-29T23:05:34Z)
- `python3 plugin/tests/run.py test_discovered_fold` → ✗ exit 1 · Ran 43 tests in 34.5s (43 jobs, 16 at a time; slowest: Fold.test_a_hosts_follow_ups_must_each_be_settled_before_it_closes 1s, Fold.test_every_way_a_host_is_closed_unread_files_its_items_as_captures 1s, Fold.test_items_over_the_allowance_are_held_shown_and_filed_best_first_next_day 1s; cpu 31.7 s; waited 14 s of 34 s wall for a slot (39%), 152 s summed over jobs) / FAILED (2 classes: test_discovered_fold.Fold.test_an_unrelated_defect_naming_a_file_in_an_open_tasks_scope_files_as_its_own_task, test_discovered_fold.Fold.test_new_files_a_task_for_an_item_about_the_open_task_it_would_fold_into) (start tree + this task's tests) [ran] [tree 1fe710e9bc8d] [world c30dcdb9a4] (2026-11-29T23:06:29Z)
- `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · Ran 0 tests in 13.6s (0 jobs, 16 at a time; slowest: ; cpu 12.1 s); 43 more green in the cache / OK [ran] [tree 1fe710e9bc8d] [world c30dcdb9a4] (2026-11-29T23:06:29Z)
- (ac 1) `python3 plugin/tests/run.py test_discovered_fold test_place 2>&1 | tail -n 25` → exit 0 · Ran 82 tests in 33.5s (3 jobs, 16 at a time; slowest: Fold 8s, Placebench 6s, Place 5s; cpu 36.7 s; waited 6 s of 34 s wall for a slot (19%), 12 s summed over jobs) / OK [ran] [tree e86becf31e41] [world c30dcdb9a4] (2026-11-29T23:18:32Z)
- (audit intent) `fm-reviewer` → MEDIUM digits and fm-words counted as subjects: fixed (dropped in _subject, test_a_shared_number_or_fm_word...). MEDIUM --new also skipped the allowance and held list: decided, documented in --new help. LOW CHANGELOG bullet kept as the docs impact. LOW reworded fixtures: decided. [tree e86becf31e41] (2026-11-29T23:21:15Z)
- (audit edge) `fm-reviewer` → no verified edge findings; traced the cli fold gate and triggers _place/replay subject gate; --from-file and --anyway with --new not traced [tree e86becf31e41] (2026-11-29T23:21:15Z)
- (audit adversary) `fm-reviewer` → destructive os.remove in triggers.py takes a fixed held-list path under the project dir, not user text: cleared; no other findings; /security-review not run: no auth, crypto, secrets, exec or deserialization touched [tree e86becf31e41] (2026-11-29T23:21:16Z)
- (ac 1) `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · Ran 0 tests in 13.1s (0 jobs, 16 at a time; slowest: ; cpu 12.3 s); 46 more green in the cache / OK [ran] [tree e86becf31e41] [world c30dcdb9a4] (2026-11-29T23:21:52Z)
- (audit intent) `fm-reviewer pass on the current diff (intent, edge, adversary); reviewer MEDIUMs fixed or decided; test_discovered_fold and test_place green (82), test_cli green (203)` → subject gate matches the title; --new never folds or appends; reviewer's number/fm and allowance findings handled [tree e86becf31e41] (2026-11-29T23:21:52Z)
- (audit edge) `fm-reviewer pass on the current diff (intent, edge, adversary); reviewer MEDIUMs fixed or decided; test_discovered_fold and test_place green (82), test_cli green (203)` → cli fold gate and triggers _place/replay traced; --from-file and --anyway with --new not traced [tree e86becf31e41] (2026-11-29T23:21:52Z)
- (audit adversary) `fm-reviewer pass on the current diff (intent, edge, adversary); reviewer MEDIUMs fixed or decided; test_discovered_fold and test_place green (82), test_cli green (203)` → os.remove in triggers.py takes a fixed path under the project dir: cleared [tree e86becf31e41] (2026-11-29T23:21:52Z)
- (ac 1) `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · Ran 46 tests in 160.7s (46 jobs, 6 at a time; slowest: Fold.test_a_hosts_follow_ups_must_each_be_settled_before_it_closes 2s, Fold.test_a_direct_creators_filings_neither_eat_the_allowance_nor_count_in_the_replay 2s, Fold.test_every_way_a_host_is_closed_unread_files_its_items_as_captures 2s; cpu 35.1 s; waited 105 s of 161 s wall for a slot (66%), 522 s summed over jobs) / OK [ran] [tree e86becf31e41e7aafa61c8f79c3f86bdf1e6cb59] [world c30dcdb9a4] (2026-11-30T00:17:04Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e86becf31e41] (2026-11-30T00:20:47Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree e86becf31e41] (2026-11-30T00:20:48Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e86becf31e41] (2026-11-30T00:20:49Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 254aa54923af] (2026-11-30T21:43:12Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 254aa54923af] (2026-11-30T21:43:14Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 254aa54923af] (2026-11-30T21:43:14Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-96 && nice -n 15 python3 plugin/tests/run.py test_discovered_fold 2>&1 | tail -n 25` → ✗ exit 1 · Ran 46 tests in 50.0s (46 jobs, 16 at a time; slowest: Fold.test_every_way_a_host_is_closed_unread_files_its_items_as_captures 1s, Fold.test_a_hosts_follow_ups_must_each_be_settled_before_it_closes 1s, Fold.test_items_over_the_allowance_are_held_shown_and_filed_best_first_next_day 1s; cpu 36.8 s; waited 22 s of 50 s wall for a slot (44%), 288 s summed over jobs; left free slots to others: a priority run 5 s of 50 s wall) / FAILED (1 classes: test_discovered_fold.Fold.test_new_still_refuses_a_near_duplicate_of_an_open_task_unless_anyway) [ran] [tree cc4cd99097b5] [world c30dcdb9a4] (2026-12-03T14:16:08Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-96 && nice -n 15 python3 plugin/tests/run.py test_discovered_fold test_capture test_place 2>&1 | tail -n 15` → exit 0 · Ran 120 tests in 89.8s (114 jobs, 16 at a time; slowest: FindProve 5s, Ship 5s, Consolidate 5s; cpu 89.8 s; waited 31 s of 90 s wall for a slot (35%), 366 s summed over jobs) / OK [ran] [tree b23416c1b051] [world c30dcdb9a4] (2026-12-03T14:17:55Z)
- (audit intent) `builder self-review at tip 5fb18ad978; lead check: trunk merged, criteria re-run in the lane` → test_discovered_fold, test_capture, test_place: 120 tests OK after trunk merge; subject gate and --new traced against T-9060 [tree b23416c1b051] (2026-12-03T14:18:08Z)
- (audit adversary) `builder self-review at tip 5fb18ad978; lead check: trunk merged, criteria re-run in the lane` → read the cli/triggers/place diff: no guard, auth, secret or exec code; the only delete is a fixed project-path held-list file; no hole [tree b23416c1b051] (2026-12-03T14:18:08Z)
- (audit edge) `builder self-review at tip 5fb18ad978; lead check: trunk merged, criteria re-run in the lane` → edge: digits and fm words dropped from subject, generic word alone, --new near-duplicate (now matches T-9060), all tested; 120 tests OK [tree b23416c1b051] (2026-12-03T14:18:09Z)
- (audit intent) `builder self-review at tip 5fb18ad978; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_discovered_fold test_place 87 OK; test_docs test_left_out test_fast_equiv 208 OK; subject gate and --new match the criterion [tree b23416c1b051] (2026-12-04T00:22:12Z)
- (audit adversary) `builder self-review at tip 5fb18ad978; lead check: trunk merged, criteria and repo-shape re-run in the lane` → diff touches cli/triggers/place/tests only: no guard, auth, secret or exec code; the only delete is a fixed project-path held-list file; no hole [tree b23416c1b051] (2026-12-04T00:22:12Z)
- (audit edge) `builder self-review at tip 5fb18ad978; lead check: trunk merged, criteria and repo-shape re-run in the lane` → digits and fm words dropped from subject, generic word alone, --new near-duplicate all tested; 87 + 208 tests OK [tree b23416c1b051] (2026-12-04T00:22:13Z)
## Log
- 2026-11-29T07:51:57Z created
- 2026-11-29T07:52:04Z set priority=urgent
- 2026-11-29T10:41:12Z planning pass: wrote interpretation, approach from one model call
- 2026-11-29T10:41:18Z planning pass: scope plugin/lib/sampo/foldcheck.py, plugin/lib/sampo/cli.py, plugin/tests/test_discovered_fold.py
- 2026-11-29T22:57:53Z lane: ~/.claude/foreman.lanes/T-7913 on foreman/T-7913
- 2026-11-29T22:57:54Z focused
- 2026-11-29T22:57:54Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-29T22:58:02Z focused
- 2026-11-29T22:59:38Z set scope=['plugin/lib/sampo/triggers.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/foldcheck.py', 'plugin/tests/test_discovered_fold.py']
- 2026-11-29T22:59:40Z scope widened: the fold rule lives in plugin/lib/sampo/triggers.py (_place, replay), not foldcheck.py; the brief's stale scope named foldcheck.py only
- 2026-11-29T23:05:20Z criterion 1 verify: `python3 plugin/tests/run.py test_capture` → `python3 plugin/tests/run.py test_discovered_fold`
- 2026-11-29T23:05:20Z criterion 1 text: a capture folds only into a task whose title or criteria share its subject, not on a shared file name alone; --new always files a task → a capture folds into a task only when its title or criteria share a subject word with the capture, not on a shared file name alone; --new always files a task
- 2026-11-29T23:05:20Z criterion 1 verify: test_capture does not exist; the fold tests live in test_discovered_fold (T-7913)
- 2026-11-29T23:06:44Z scope: CHANGELOG.md gets the one-line fold change (docs impact of the subject rule)
- 2026-11-29T23:11:43Z set scope=['plugin/lib/sampo/triggers.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/foldcheck.py', 'plugin/lib/sampo/place.py', 'plugin/tests/test_discovered_fold.py', 'plugin/tests/test_place.py', 'CHANGELOG.md']
- 2026-11-29T23:11:46Z scope: place.py (the join advice judges by the same subject test) and test_place.py (its fixture texts), CHANGELOG.md (docs impact); from the audit's adversary and edge lenses
- 2026-11-29T23:11:46Z criterion 1 text: a capture folds into a task only when its title or criteria share a subject word with the capture, not on a shared file name alone; --new always files a task → a capture folds into a task only when its title or criteria share a subject word with the capture, not on a shared file name alone; --new never folds or appends a discovered item
- 2026-11-29T23:21:11Z NUMBERS: none: _subject runs once per capture over open briefs' titles and criteria (set intersection, no subprocess, no hook path); reviewer found no per-hook cost
- 2026-11-29T23:22:12Z done
- 2026-11-29T23:22:24Z committed 3b3f77a017 (6 files)
- 2026-11-30T00:14:18Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T03:29:53Z land: parked: its change lands in plugin/lib/sampo/cli.py::_build_parser (task T-6630 (session 1b85db21)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-01T01:24:13Z left out of a merge train: its merge turns the repo-shape classes red (test_rename_scan.RenameScan)
- 2026-12-01T01:27:07Z land: parked: its merge turns the repo-shape classes red (test_rename_scan.RenameScan)
- 2026-12-02T00:29:28Z blocked: the land parked the lane: red_after_merge (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T05:26:24Z lane removed: ~/.claude/foreman.lanes/T-7913 (branch foreman/T-7913 kept: not merged)
- 2026-12-03T05:27:24Z unblocked
- 2026-12-03T05:30:18Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7913.builder.md
- 2026-12-03T06:46:51Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-96: its start point is now this checkout's (was 6f55c5dc8); work done in the other is not in this diff
- 2026-12-03T06:46:51Z focused
- 2026-12-03T06:50:48Z focused
- 2026-12-03T07:40:19Z lane pilot: lane pilot resolve gave up on the stopped lane after 2 tries (causes: unmerged, unmerged): the lane waits for a person
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6763 [FIX M, planned, 9 steps] Batch: Sampo capture files a capture into anot…; FIX: sampo capture folds a discovered i…; A task's own builder is bloc…
- T-5723 [FIX M, done, 3 steps] The builder brief's "Defects this project keeps shipping" section (lanes.py ~3297) is… — lesson: a substring filter needs the same junk flo…
- T-6831 [PERFORMANCE M, active, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesson…
- decision 2026-11-29: criteria 7 (test_close_one_view) and 8 (test_lanes RedFirst) stay as written: both pass on the start tree (base + lane test files), so the bugs they…
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-29): CHANGELOG.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/place.py, plugin/lib/sampo/triggers.py, plugin/tests/test_discovered_fold.py, plugin/tests/test_place.py; re-ground the plan against them before editing
## Why not caught
test_discovered_fold: a fixture sharing only a file name with its host should have failed; test_an_unrelated_defect_naming_a_file... now pins it
## Lessons
- a fold rule keyed on a shared file name needs a subject gate in the live and replay paths, and fixtures must share a subject word with their host
## Plan gaps
- failed first: step 1 Reproduce: T-5290 (redaction; scope cli.py, cost.py) holds 8 open follow-ups on conflict markers, t…
## Files touched
- plugin/lib/sampo/triggers.py
- plugin/tests/test_discovered_fold.py
- plugin/lib/sampo/cli.py
- CHANGELOG.md
- plugin/lib/sampo/place.py
- plugin/tests/test_place.py
