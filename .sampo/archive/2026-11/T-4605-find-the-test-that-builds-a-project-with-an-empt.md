---
id: T-4605
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T04:10:38Z
updated: 2026-11-14T15:06:45Z
builder_model: haiku
base: e4dc048748667d142e1388d4ab23649949c833f4
base_tree: 56c00cdaf29e06c11e73b46d49616bc7829fc594
predict_minutes: 66
predict_attempts: 1
plan0_at: 2026-11-14T08:19:06Z
plan0_scope: []
builder_returned: 2026-11-14T08:44:33Z
lane_stop: merged 2026-11-14T09:31:10Z
verified: strong
unproven: [docs, meaning]
lane_verified: c65ce473755d78ad3ffca9f1c9a1b6a8420a8e3e
---
# Find the test that builds a Project with an empty or relative state folder and leaked…
## Raw request
> FIX: find the test that builds a Project with an empty or relative state folder and leaked plugin/tests/briefs-closed.json into the repo (committed by accident in a close commit 2026-11-13; T-4600 guards load_briefs and ignores the file kind but did not name the test); also: closes after the first in one land still rerun the linked tests when only a non-code file (CHANGELOG, a brief) differs from the recorded pass
## Interpretation
Reading 1 (chosen): two leftovers of T-4600. First: plugin/tests/test_doctor.py line 160 (test_low_disk_warns) builds core.Project(name, path, '') with an empty state folder for three projects, the only test besides T-4600's own guard test that does; a doctor path that loads their briefs wrote briefs-closed.json relative to the working directory plugin/tests, and one was committed by accident on 2026-11-13. Wanted: that test gives each project a real temp state folder, and a test proves that running test_doctor leaves no new file in plugin/tests. Second: when several tasks are closed in one land, each close after the first reruns the linked tests although only a non-code file (CHANGELOG.md, a brief, the sync mirror) differs from the tree the gate pass was recorded on. Wanted: find where a close decides whether a recorded pass still holds (the code-tree key T-4600 touched), list which paths it counts, and leave out the files a close itself writes (the changelog, briefs, the sync mirror) so the second close in a row reuses the pass; measured by the Close steps line (verify seconds near 0 on the second close). If the second part turns out to be already covered since T-4600 (the train output says 'sampo check now reuses this pass while only CHANGELOG.md and the sync mirror change'), prove that with a test and report it. Reading 2 (ruled out): ignore more file kinds in .gitignore only; the test would still write stray files. Reading 3 (ruled out): never rerun tests at close; a code change between closes must rerun.
## Assumptions (confidence)
## Acceptance criteria
- [x] test_doctor's projects use real temp state folders and running it leaves no new file in plugin/tests, and a second close in a row with only close-written files changed reuses the recorded pass while a code change reruns — verify with `python3 plugin/tests/run.py test_close_reuse_row test_doctor`
## Non-goals
A code change between closes still reruns the linked tests; no gate is skipped; .gitignore is not the fix.
## Approach (options → choice → why)
1) use what exists: ForemanTestCase's temp dirs in plugin/tests/helpers.py, core.load_briefs' absolute-state-dir guard from T-4600, the gate-pass reuse code (grep 'reuses this pass' and the code-tree key in the check and close code), the Close steps timing line. Measure: a test that test_low_disk_warns' projects have absolute state dirs and that the doctor check writes nothing under the working directory; a test with two closes in a row over a fixture project where only the changelog and a brief changed between them: the second reuses the pass (no test subprocess), and with a code file changed it reruns. Likely outcome: no stray index files and second closes in seconds; fails if: the rerun has another cause than the tree key (then name it in the report with the evidence and fix that). 2) make Project refuse an empty state folder at construction so no caller can write relative files. Likely outcome: the whole class of leak is impossible; fails if: other callers legitimately build path-only Projects (doctor's disk check does) and break. 3) batch the closes of one land into a single gate run up front and skip per-close verification entirely. Likely outcome: one run per land; fails if: a hand close outside a land still reruns, and a failing member hides behind the batch. Choice 1 (80%).
## Risks and rollback
Risk: leaving a file out of the tree key that tests depend on (a brief read by a test) reuses a stale pass; only files a close itself writes are left out, named one by one. Rollback: revert the commit.
Blast radius (sampo graph blast): co-changes MASTER.md, plugin/lib/sampo/doctor.py, plugin/lib/fmcli.py, plugin/lib/fmgenesis.py, plugin/tests/test_genesis.py; past FIXes T-2261, T-2334, T-2413, T-2423, T-2430.
## Execution prompt
## Steps
1. [x] fix test_doctor's projects; failing test for no stray file; find the pass-reuse decision and what it counts; failing tests in plugin/tests/test_close_reuse_row.py for the two-closes cases; the fix or the proof it already holds; map note in docs/map/ops-2.md or files-lib-4.md
## Resume here
<!-- auto -->
- 2026-11-14T08:23:49Z step 1/1: fix test_doctor's projects; failing test for no stray file; find the pass-reuse decision and what it counts; failing tests in plugin/tests/test_close_reuse_row.py for the two-closes cases; the fix or the proof it already holds; map note in docs/map/ops-2.md or files-lib-4.md
- git: worktree-agent-a5d2380652beec858; 4 uncommitted: docs/map/ops-2.md, plugin/tests/test_close_step_times.py, plugin/tests/test_doctor.py, plugin/tests/test_close_reuse_row.py
- touched since last checkpoint: plugin/tests/test_doctor.py, plugin/tests/test_close_step_times.py, docs/map/ops-2.md, plugin/tests/test_close_reuse_row.py
## Docs impact
docs/map/ops-2.md (close reuse over a land)
## Verification evidence
- `python3 plugin/tests/run.py test_close_reuse_row` → ✗ exit 1 · Ran 8 tests in 18.8s (7 jobs, 8 at a time; slowest: CloseReuseRow.test_a_code_change_between_the_closes_reruns_them 5s, CloseReuseRow.test_a_second_close_after_only_a_changelog_and_a_mirror_brief_changed_reuses_the_pass 4s, NoEmptyStateFolder 1s; cpu 12.1 s; waited 6 s of 19 s wall for a slot (30%), 25 s summed over jobs) / FAILED (1 classes: test_close_reuse_row.CloseReuseRow.test_a_green_post_merge_suite_on_the_same_code_tree_covers_what_the_train_did_not_run) (start tree + this task's tests) [ran] [tree d69710cde578] [world c30dcdb9a4] (2026-11-14T08:26:50Z)
- `python3 plugin/tests/run.py test_close_reuse_row` → ✗ exit 1 · Ran 6 tests in 11.3s (6 jobs, 8 at a time; slowest: CloseReuseRow.test_a_code_change_between_the_closes_reruns_them 5s, CloseReuseRow.test_a_second_close_after_only_a_changelog_and_a_mirror_brief_changed_reuses_the_pass 5s, CloseReuseRow.test_a_pending_or_other_tree_post_merge_run_covers_nothing 1s; cpu 7.0 s; waited 6 s of 11 s wall for a slot (55%), 18 s summed over jobs); 2 more green in the cache / FAILED (1 classes: test_close_reuse_row.CloseReuseRow.test_a_green_post_merge_suite_on_the_same_code_tree_covers_what_the_train_did_not_run) [ran] [tree d69710cde578] [world c30dcdb9a4] (2026-11-14T08:26:50Z)
- (step 1) `python3 plugin/tests/run.py test_close_reuse_row test_close_step_times test_doctor test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → exit 0 · Ran 394 tests in 281.7s (205 jobs, 8 at a time; slowest: PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 37s, Fences.test_a_panel_that_quits_or_hangs_never_passes 33s, RenameScan.test_no_fm_only_command_regex 13s; cpu 178.8 s; waited 250 s of 282 s wall for a slot (89%), 1785 s summed over jobs); 286 more green in the cache; joined 1 (2 tests green in a run beside this one) / OK [ran] [tree c6a6eb25c2a6] [world c30dcdb9a4] (2026-11-14T08:44:17Z)
- (audit intent) `read the report and cli._pm_green_here with its call in _cached_pass against the request: test_doctor's projects get real temp state folders and a source scan fails any test building a Project with an empty state folder; when a train's affected-only pass ran fewer modules than a close's linked tests, a green post-merge full suite on the exact same code tree covers the rest; pending, failed or after-revert records cover nothing; at most 5 records read and only on a miss` → held: 394 tests green, the new post-merge case red first; reuse needs an exact code-tree match and a green state, so a code change still reruns; open: the cause of the 27-minute T-4607 rerun is inferred from its receipt, not measured after the fix [tree a64419ff830c] (2026-11-14T08:44:45Z)
- (audit edge) `read the report and cli._pm_green_here with its call in _cached_pass against the request: test_doctor's projects get real temp state folders and a source scan fails any test building a Project with an empty state folder; when a train's affected-only pass ran fewer modules than a close's linked tests, a green post-merge full suite on the exact same code tree covers the rest; pending, failed or after-revert records cover nothing; at most 5 records read and only on a miss` → held: 394 tests green, the new post-merge case red first; reuse needs an exact code-tree match and a green state, so a code change still reruns; open: the cause of the 27-minute T-4607 rerun is inferred from its receipt, not measured after the fix [tree a64419ff830c] (2026-11-14T08:44:45Z)
- (audit adversary) `read the report and cli._pm_green_here with its call in _cached_pass against the request: test_doctor's projects get real temp state folders and a source scan fails any test building a Project with an empty state folder; when a train's affected-only pass ran fewer modules than a close's linked tests, a green post-merge full suite on the exact same code tree covers the rest; pending, failed or after-revert records cover nothing; at most 5 records read and only on a miss` → held: 394 tests green, the new post-merge case red first; reuse needs an exact code-tree match and a green state, so a code change still reruns; open: the cause of the 27-minute T-4607 rerun is inferred from its receipt, not measured after the fix [tree a64419ff830c] (2026-11-14T08:44:46Z)
- (audit intent) `re-read after merging the trunk (T-4611, T-4614): a close counts a green post-merge full suite on the exact same code tree when the train's affected-only pass ran too few modules; test_doctor uses real state folders and a scan forbids empty ones` → held: merge clean; exact tree match and green state required, a code change reruns; the T-4607 rerun's cause is inferred [tree 56c00cdaf29e] (2026-11-14T08:56:19Z)
- (audit edge) `re-read after merging the trunk (T-4611, T-4614): a close counts a green post-merge full suite on the exact same code tree when the train's affected-only pass ran too few modules; test_doctor uses real state folders and a scan forbids empty ones` → held: merge clean; exact tree match and green state required, a code change reruns; the T-4607 rerun's cause is inferred [tree 56c00cdaf29e] (2026-11-14T08:56:20Z)
- (audit adversary) `re-read after merging the trunk (T-4611, T-4614): a close counts a green post-merge full suite on the exact same code tree when the train's affected-only pass ran too few modules; test_doctor uses real state folders and a scan forbids empty ones` → held: merge clean; exact tree match and green state required, a code change reruns; the T-4607 rerun's cause is inferred [tree 56c00cdaf29e] (2026-11-14T08:56:21Z)
- `python3 plugin/tests/run.py test_close_reuse_row` → ✗ exit 1 · Ran 8 tests in 14.8s (7 jobs, 8 at a time; slowest: CloseReuseRow.test_a_code_change_between_the_closes_reruns_them 4s, CloseReuseRow.test_a_second_close_after_only_a_changelog_and_a_mirror_brief_changed_reuses_the_pass 3s, CloseReuseRow.test_a_pending_or_other_tree_post_merge_run_covers_nothing 1s; cpu 12.3 s) / FAILED (1 classes: test_close_reuse_row.CloseReuseRow.test_a_green_post_merge_suite_on_the_same_code_tree_covers_what_the_train_did_not_run) (start tree + this task's tests) [ran] [tree 9cea926fea31] [world c30dcdb9a4] (2026-11-14T09:34:00Z)
- `python3 plugin/tests/run.py test_close_reuse_row` → exit 0 · Ran 0 tests in 5.4s (0 jobs, 8 at a time; slowest: ; cpu 2.8 s); 8 more green in the cache / OK [ran] [tree 9cea926fea31] [world c30dcdb9a4] (2026-11-14T09:34:00Z)
- (ac 1) `python3 plugin/tests/run.py test_close_reuse_row test_doctor` → exit 0 · Ran 67 tests in 215.6s (19 jobs, 8 at a time; slowest: ViewsRepair 10s, LockProbe 6s, Command 5s; cpu 27.6 s; waited 202 s of 216 s wall for a slot (94%), 610 s summed over jobs); 182 more green in the cache / OK [ran] [tree 9cea926fea31] [world c30dcdb9a4] (2026-11-14T09:37:53Z)
- (audit intent) `read the landed diff: cli._pm_green_here lets a close count a green post-merge full suite on the exact same code tree when the train's affected-only pass ran too few modules; test_doctor's projects use real temp state folders and a scan forbids empty ones` → both leftovers of T-4600 are covered, the leak's source test fixed and pinned, the reuse over a land pinned and widened [tree 9cea926fea31] (2026-11-14T09:37:53Z)
- (audit edge) `read the landed diff: cli._pm_green_here lets a close count a green post-merge full suite on the exact same code tree when the train's affected-only pass ran too few modules; test_doctor's projects use real temp state folders and a scan forbids empty ones` → pending, failed and after-revert post-merge records cover nothing; a code change between closes reruns [tree 9cea926fea31] (2026-11-14T09:37:53Z)
## Log
- 2026-11-14T04:10:38Z created
- 2026-11-14T07:35:25Z found: plugin/tests/test_doctor.py:160 builds core.Project(name, path, '') (empty state dir) for three projects; the only non-guard test that does; a doctor path that loads their briefs wrote briefs-closed.json relative to the cwd plugin/tests. Fix: give them a temp state dir each
- 2026-11-14T08:09:39Z planned: it has criteria and steps
- 2026-11-14T08:18:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4605.builder.md
- 2026-11-14T08:19:06Z focused
- 2026-11-14T08:19:06Z predicted from its closes: 66 min, 1 attempt(s)
- 2026-11-14T08:24:24Z focused
- 2026-11-14T08:44:33Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T09:31:10Z merged worktree-agent-a5d2380652beec858 in merge train
- 2026-11-14T09:33:12Z land: close refused: T-4605 not finished, nothing ran:; no red→green proof: sampo task prove T-4605 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4605 --run "<test cmd>", both times), or say why there is none (sampo task set T-4605 --section "Regression test" --text "none: <why>"); its lane is kept @ 51075a61de55 65822baad b42d7f5c77da
- 2026-11-14T09:38:23Z done
- 2026-11-14T09:39:27Z verified: the full suite is green on c65ce4737, which contains c65ce4737
- 2026-11-14T15:06:45Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a5d2380652beec858
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-4600 [PERFORMANCE M, done, 1 steps] PERF: each close a land or a multi-id lane merge makes takes about 10 minutes although a… — lesson: A reuse key built from the whol…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
## Close fields
CHANGELOG: A close now counts on a green post-merge full suite on its own code tree when the train's affected-only pass ran too few modules, and test_doctor's projects use real state folders so no index file leaks into plugin/tests (T-4605).
TITLE: Closes reuse the post-merge green suite on the same code tree; test_doctor uses real state folders (T-4605)
LESSON: When a cached pass is keyed on a narrower run than the work needs, look for the broader run that already verified the same tree before rerunning; and pin "what a close writes does not move the key" with a test.
NUMBERS: none: the T-4607 rerun (27 min, about 480 modules) is from its receipt and the cause is inferred, so no before/after was measured.
DOCS: docs/map/ops-2.md (close reuse over a land, `_pm_green_here`, test_close_reuse_row).
WHY-NOT-CAUGHT: none: no test tied a close's linked-test set to the train's affected-only pass and the post-merge verify, and test_doctor's empty-state project leaked silently until T-4600's guard.
## Measurements
none: the T-4607 rerun (27 min, about 480 modules) is from its receipt and the cause is inferred, so no before/after was measured.
## Why not caught
none: no test tied a close's linked-test set to the train's affected-only pass and the post-merge verify, and test_doctor's empty-state project leaked silently until T-4600's guard.
## Lessons
- When a cached pass is keyed on a narrower run than the work needs, look for the broader run that already verified the same tree before rerunning
## Files touched
- plugin/tests/test_doctor.py
- plugin/tests/test_close_reuse_row.py
- plugin/tests/test_close_step_times.py
- docs/map/ops-2.md
- plugin/lib/sampo/cli.py
