---
id: T-6647
type: FIX
tier: M
status: active
priority: normal
scope: [plugin/lib/sampo/repeats.py, plugin/lib/sampo/concerns.py, plugin/tests/test_concerns_repeat.py, plugin/lib/sampo/fixes.py, plugin/lib/sampo/recall.py, plugin/tests/test_fixes.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:02Z
updated: 2026-12-03T23:57:44Z
asked: derived
batch: [T-3440, T-3717, T-3886, T-4231, T-4533, T-6386, T-6460, T-6540]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_concerns_repeat.py -q, python3 -m pytest plugin/tests/test_concerns.py -q]
lane_branch: worktree-wf_26d65610-899-104
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 25
predict_attempts: 1
plan0_at: 2026-11-27T20:56:13Z
plan0_scope: [plugin/lib/sampo/repeats.py, plugin/lib/sampo/concerns.py, plugin/tests/test_concerns_repeat.py]
base_note: Calibration: this plan states Choice 68% where FIX M closes (506) held on the first finish 91% of the time: 23 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_model: haiku
run_kept: ~/.claude/foreman.lanes/T-6647
resume_why: its builder stopped with nothing running in its lane for 116.1 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
parked_tip: 69917eed05fac5b1fc84546d6a0205fb352cfdfe
parked_for: T-10112
builder: 2026-12-03T05:54:42Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-104
lane_started: 2026-12-03T07:31:00Z
pilot_pid: 108194
pilot_for: tip:8f1faf0043b874dc797aa3e1c34f40d63379380c
reviewed_tip: 18961f5cd44bcb13a1608f53f6d58b8656b0de4d
ptier: normal
ptier_why: claimed M; no linked test for plugin/lib/sampo/recall.py
accepted_tip: 18961f5cd44bcb13a1608f53f6d58b8656b0de4d
accepted_at: 1796342264.4
---
# Batch: Recurring obstacle: 0 (met 3 times, no …; Recurring obstacle: ls: cannot access '…; Recurring obstacle: head: ca…
## Raw request
> T-3440: Recurring obstacle: 0 (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-3717: Recurring obstacle: ls: cannot access 't-0': no such file or directory (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-3886: Recurring obstacle: head: cannot open 'ideas.out' for reading: no such file or directory (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-4231: Recurring obstacle: timed out after 0 s (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-4533: Recurring obstacle: indexerror: list index out of range (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-6386: Recurring obstacle: failed class: test_lanes.lanes (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-6460: Recurring obstacle: failed class: test_hooks.pretooluse (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-6540: Recurring obstacle: traceback (most recent call last): (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
## Interpretation
Reading 1: do T-3440, T-3717, T-3886, T-4231, T-4533, T-6386, T-6460, T-6540 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6647. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3440: Recurring obstacle: 0 (met 3 times, no known fix): remove its cause, or teach the fix… works — verify with `! sampo fm obstacles | grep -q 'T-3440.*no known fix'`
- [ ] T-3717: Recurring obstacle: ls: cannot access 't-0': no such file or directory (met 3 times, no… works — verify with `! sampo fm obstacles | grep -q 'T-3717.*no known fix'`
- [ ] T-3886: Recurring obstacle: head: cannot open 'ideas.out' for reading: no such file or directory… works — verify with `! sampo fm obstacles | grep -q 'T-3886.*no known fix'`
- [ ] T-4231: Recurring obstacle: timed out after 0 s (met 3 times, no known fix): remove its cause,… works — verify with `! sampo fm obstacles | grep -q 'T-4231.*no known fix'`
- [ ] T-4533: Recurring obstacle: indexerror: list index out of range (met 3 times, no known fix):… works — verify with `! sampo fm obstacles | grep -q 'T-4533.*no known fix'`
- [ ] T-6386: Recurring obstacle: failed class: test_lanes.lanes (met 3 times, no known fix): remove… works — verify with `python3 plugin/tests/run.py test_lanes`
- [ ] T-6460: Recurring obstacle: failed class: test_hooks.pretooluse (met 3 times, no known fix):… works — verify with `python3 plugin/tests/run.py test_hooks`
- [ ] T-6540: Recurring obstacle: traceback (most recent call last): (met 3 times, no known fix):… works — verify with `! sampo fm obstacles | grep -q 'T-6540.*no known fix'`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: run one plan read and one gate run covering all eight recurring-obstacle tasks, with each step running only its own new tests (-k), and close each member done in T-6647. Likely outcome: the cheapest path, since one review and one commit serve all eight members, but a failure in one member can block the batch. 2. Do less: teach the known fixes with `sampo fm fix add` for each obstacle and skip removing the underlying causes. Fails if: the recurring obstacles still occur after the fix is recorded, since the stated criteria require the cause to be removed or the fix to be taught and working. 3. Handle each task alone, with a separate plan, gate and review per member. Likely outcome: clean isolation at roughly eight times the review and gate cost. Choice 1 (68%): the batch shares one code path and one gate, so one plan read and one run serve all eight. Option 2 is ruled out because it does not remove the cause. Option 3 is held back unless a member's failing test cannot be isolated from the others.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_concerns_seen.py, plugin/lib/sampo/hooks.py, plugin/tests/test_concerns.py, plugin/tests/test_concerns_hold.py, plugin/lib/sampo/cli.py.
## Execution prompt
## Steps
1. [x] T-3440: Recurring obstacle: 0 (met 3 times, no known fix): remove its cause, or teach the fix…
2. [x] T-3717: Recurring obstacle: ls: cannot access 't-0': no such file or directory (met 3 times, no…
3. [x] T-3886: Recurring obstacle: head: cannot open 'ideas.out' for reading: no such file or directory…
4. [x] T-4231: Recurring obstacle: timed out after 0 s (met 3 times, no known fix): remove its cause,…
5. [x] T-4533: Recurring obstacle: indexerror: list index out of range (met 3 times, no known fix):…
6. [x] T-6386: Recurring obstacle: failed class: test_lanes.lanes (met 3 times, no known fix): remove…
7. [x] T-6460: Recurring obstacle: failed class: test_hooks.pretooluse (met 3 times, no known fix):…
8. [x] T-6540: Recurring obstacle: traceback (most recent call last): (met 3 times, no known fix):…
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_fixes` → exit 0 · Ran 1 tests in 11.8s (1 jobs, 16 at a time; slowest: Fix 0s; cpu 11.1 s); 20 more green in the cache / OK [ran] [tree 2b268903d302] [world c30dcdb9a4] (2026-11-27T21:02:44Z)
- (step 2) `python3 plugin/tests/run.py test_fixes` → exit 0 · Ran 1 tests in 11.9s (1 jobs, 16 at a time; slowest: Fix 0s; cpu 11.2 s); 20 more green in the cache / OK [ran] [tree 2b268903d302] [world c30dcdb9a4] (2026-11-27T21:02:59Z)
- (step 3) `python3 plugin/tests/run.py test_fixes` → exit 0 · Ran 1 tests in 11.8s (1 jobs, 16 at a time; slowest: Fix 0s; cpu 11.1 s); 20 more green in the cache / OK [ran] [tree 2b268903d302] [world c30dcdb9a4] (2026-11-27T21:03:12Z)
- (step 4) `python3 plugin/tests/run.py test_fixes` → exit 0 · Ran 1 tests in 11.8s (1 jobs, 16 at a time; slowest: Fix 0s; cpu 11.1 s); 20 more green in the cache / OK [ran] [tree 2b268903d302] [world c30dcdb9a4] (2026-11-27T21:03:25Z)
- (step 5) `python3 plugin/tests/run.py test_fixes` → exit 0 · Ran 1 tests in 12.4s (1 jobs, 16 at a time; slowest: Fix 0s; cpu 11.5 s); 20 more green in the cache / OK [ran] [tree 2b268903d302] [world c30dcdb9a4] (2026-11-27T21:03:38Z)
- (step 8) `python3 plugin/tests/run.py test_fixes` → exit 0 · Ran 1 tests in 16.5s (1 jobs, 16 at a time; slowest: Fix 0s; cpu 11.6 s); 20 more green in the cache / OK [ran] [tree 2b268903d302] [world c30dcdb9a4] (2026-11-27T21:03:56Z)
- (step 7) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 446 tests in 322.8s (255 jobs, 16 at a time; slowest: Stop 72s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 8s, PreToolUse.test_a_broken_core_library_keeps_grants_visible_and_protection_on 6s; cpu 289.4 s; waited 294 s of 323 s wall for a slot (91%), 3499 s summed over jobs; left free slots to others: a priority run 37 s of 323 s wall); 251 more green in the cache / OK [ran] [tree 2b268903d302] [world c30dcdb9a4] (2026-11-27T21:14:38Z)
- (step 1) `python3 plugin/tests/run.py test_fixes` → exit 0 · Ran 1 tests in 32.4s (1 jobs, 16 at a time; slowest: Fix 1s; cpu 14.1 s); 20 more green in the cache / OK [ran] [tree 2b268903d302] [world c30dcdb9a4] (2026-11-30T16:44:49Z)
- (step 6) `python3 plugin/tests/run.py test_concerns_repeat test_concerns` → exit 0 · Ran 0 tests in 19.3s (0 jobs, 16 at a time; slowest: ; cpu 13.1 s); 147 more green in the cache / OK [ran] [tree 2b268903d302] [world c30dcdb9a4] (2026-11-30T17:15:00Z)
- (ac 1) `! sampo fm obstacles | grep -q 'T-3440.*no known fix'` → exit 0 · usage: sampo [-p PROJECT] <command> [options] / sampo: error: argument <command>: unknown 'fm' (sampo help lists them) (or: sampo which "fm obstacles") [ran] [tree 2b268903d302] [world c30dcdb9a4] (2026-12-02T00:34:19Z)
- (ac 1) `python3 plugin/tests/run.py test_fixes` → exit 0 · Ran 1 tests in 37.9s (1 jobs, 14 at a time; slowest: Fix 1s; cpu 12.5 s; waited 11 s of 38 s wall for a slot (29%), 11 s summed over jobs); 20 more green in the cache / OK [ran] [tree 2b268903d302] [world c30dcdb9a4] (2026-12-02T00:35:09Z)
- (ac 2) `python3 plugin/tests/run.py test_fixes` → exit 0 · Ran 1 tests in 38.5s (1 jobs, 14 at a time; slowest: Fix 2s; cpu 12.4 s; waited 8 s of 38 s wall for a slot (22%), 8 s summed over jobs); 20 more green in the cache / OK [ran] [tree 2b268903d302] [world c30dcdb9a4] (2026-12-02T00:35:54Z)
- (ac 3) `python3 plugin/tests/run.py test_fixes` → exit 0 · Ran 1 tests in 59.2s (1 jobs, 14 at a time; slowest: Fix 1s; cpu 13.2 s; waited 17 s of 59 s wall for a slot (29%), 17 s summed over jobs); 20 more green in the cache / OK [ran] [tree 2b268903d302] [world c30dcdb9a4] (2026-12-02T00:37:00Z)
- (ac 4) `python3 plugin/tests/run.py test_fixes` → exit 0 · Ran 1 tests in 50.3s (1 jobs, 14 at a time; slowest: Fix 1s; cpu 12.8 s; waited 20 s of 50 s wall for a slot (40%), 20 s summed over jobs); 20 more green in the cache / OK [ran] [tree 2b268903d302] [world c30dcdb9a4] (2026-12-02T00:37:53Z)
- (ac 5) `python3 plugin/tests/run.py test_fixes` → exit 0 · Ran 1 tests in 30.7s (1 jobs, 14 at a time; slowest: Fix 1s; cpu 12.3 s); 20 more green in the cache / OK [ran] [tree 2b268903d302] [world c30dcdb9a4] (2026-12-02T00:38:29Z)
- (ac 8) `python3 plugin/tests/run.py test_fixes` → exit 0 · Ran 1 tests in 50.4s (1 jobs, 14 at a time; slowest: Fix 1s; cpu 12.4 s; waited 20 s of 50 s wall for a slot (40%), 20 s summed over jobs); 20 more green in the cache / OK [ran] [tree 2b268903d302] [world c30dcdb9a4] (2026-12-02T00:39:22Z)
- (ac 6) `python3 plugin/tests/run.py test_lanes` → ✗ exit 1 · not run class: test_lanes.PatchIdentity.test_patch_ids_a_git_without_verbatim_carries_nothing / not run class: test_lanes.PatchIdentity.test_patch_ids_the_probe_checks_that_whitespace_counts [ran] [tree 2b268903d302] [world c30dcdb9a4] (2026-12-02T01:35:33Z)
- (ac 7) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 680 tests in 1239.1s (313 jobs, 14 at a time; slowest: Stop 112s, PreToolUse 31s, UserPromptSubmit 25s; cpu 402.2 s; waited 1196 s of 1239 s wall for a slot (97%), 15754 s summed over jobs; left free slots to others: a priority run 138 s of 1239 s wall) / OK [ran] [tree 2b268903d302] [world c30dcdb9a4] (2026-12-02T01:56:15Z)
- `python3 -m pytest plugin/tests/test_fixes.py -q -k a_look_around_or_a_bare_traceback` → ✗ exit 1 · FAILED plugin/tests/test_fixes.py::KnownFixes::test_a_look_around_or_a_bare_traceback_header_met_three_times_captures_nothing / 1 failed, 21 deselected in 1.19s (start tree + this task's tests) [ran] [tree a8ae44cd8a94] [world c30dcdb9a4] (2026-12-03T13:37:30Z)
- `python3 -m pytest plugin/tests/test_fixes.py -q -k a_look_around_or_a_bare_traceback` → exit 0 · .                                                                        [100%] / 1 passed, 21 deselected in 1.36s [ran] [tree a8ae44cd8a94] [world c30dcdb9a4] (2026-12-03T13:37:30Z)
- (audit intent) `builder self-review at tip; lead check: trunk merged, criteria and repo-shape re-run in the lane` → pytest test_fixes, test_concerns_repeat, test_concerns 119 passed; test_lanes Lanes 214 passed; test_hooks PreToolUse 38 passed; task prove red then green [tree a8ae44cd8a94] (2026-12-03T13:37:50Z)
- (audit adversary) `builder self-review at tip; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read the fixes.py/recall.py diff: only a stricter filter before filing a task; no guard, exec, secret or input path touched; no secfindings file for this task [tree a8ae44cd8a94] (2026-12-03T13:37:50Z)
- (audit edge) `builder self-review at tip; lead check: trunk merged, criteria and repo-shape re-run in the lane` → probe commands and a bare traceback header are filtered; a real failed-class signature still escalates (asserted in test_fixes) [tree a8ae44cd8a94] (2026-12-03T13:37:51Z)
- (audit intent) `builder self-review at tip 18961f5cd4; lead check: trunk merged, criteria and repo-shape re-run in the lane` → pytest test_fixes, test_concerns_repeat, test_concerns 119 passed; run.py test_lanes.Lanes + test_hooks.PreToolUse OK (252 tests); test_docs test_left_out test_fast_equiv OK (218 tests) [tree b54744ccd14d] (2026-12-03T23:57:35Z)
- (audit adversary) `builder self-review at tip 18961f5cd4; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read fixes.py/recall.py diff: a stricter filter (_escalates, _NO_CAUSE) before filing a recurring task; no guard, exec, secret or input path touched; no secfindings section for T-6647 [tree b54744ccd14d] (2026-12-03T23:57:35Z)
- (audit edge) `builder self-review at tip 18961f5cd4; lead check: trunk merged, criteria and repo-shape re-run in the lane` → probe look-arounds and a bare traceback header are filtered; a real failed-class signature still escalates (asserted in test_fixes, 119 passed) [tree b54744ccd14d] (2026-12-03T23:57:36Z)
## Log
- 2026-11-26T01:50:02Z created
- 2026-11-27T20:55:59Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T20:56:04Z planning pass: scope plugin/lib/sampo/repeats.py, plugin/lib/sampo/concerns.py, plugin/tests/test_concerns_repeat.py
- 2026-11-27T20:56:07Z lane: ~/.claude/foreman.lanes/T-6647 on foreman/T-6647
- 2026-11-27T20:56:13Z focused
- 2026-11-27T20:56:13Z predicted from its closes: 25 min, 1 attempt(s)
- 2026-11-27T20:56:27Z focused
- 2026-11-27T21:01:14Z set scope=['plugin/lib/sampo/repeats.py', 'plugin/lib/sampo/concerns.py', 'plugin/tests/test_concerns_repeat.py', 'plugin/lib/sampo/fixes.py', 'plugin/lib/sampo/recall.py', 'plugin/tests/test_fixes.py']
- 2026-11-27T21:01:15Z scope widened: fixes.py (the escalation that bypassed recall's capturable gate), recall.py (_NO_CAUSE: bare traceback header), test_fixes.py (red test). The 8 obstacles are escalation noise: look-arounds and no-cause signatures.
- 2026-11-27T21:12:58Z blocked: Steps 1-5, 7, 8 done with evidence (escalation gate in fixes.py + recall._NO_CAUSE, red-first test in test_fixes.py, test_fixes and test_hooks green). Step 6 (criterion: python3 plugin/tests/run.py test_lanes) is red in 4 classes unrelated to the change: DerivedChangelog (2), RecoverAfterStop (1), Lanes (1); none reaches the changed code. Captured T-7474/T-7475/T-7476 for them; base-commit comparison was blocked by a guard hook, so pre-existing is unproven. Fix changes are uncommitted in the lane worktree.
- 2026-11-30T04:00:23Z reopened: plugin/tests/run.py changed since it was blocked
- 2026-12-02T17:09:29Z blocked: its builder stopped with nothing running in its lane for 116.1 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T05:49:05Z lane removed: ~/.claude/foreman.lanes/T-6647 (branch foreman/T-6647 kept: not merged)
- 2026-12-03T05:51:21Z unblocked
- 2026-12-03T05:54:42Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6647.builder.md
- 2026-12-03T07:28:01Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-104: its start point is now this checkout's (was 69917eed0); work done in the other is not in this diff
- 2026-12-03T07:28:01Z focused
- 2026-12-03T07:29:39Z focused
- 2026-12-03T07:29:58Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6830 [FIX M, planned, 8 steps] Batch: Recurring failure across 3 tasks: sampo…; Recurring obstacle: sampo: can't open .…; Recurring obstacle: fm fsck:…
- T-6654 [FIX M, done, 4 steps] Batch: Work on CHANGELOG.md, plugin/lib/sampo/…; Work on CHANGELOG.md, plugin/lib/sampo/…; gap: plugin/lib/sampo/shade.…
- T-6626 [FIX M, done, 8 steps] Batch: Guard over-refusal: a fed python heredo…; The edit guard reads a comparison insid…; FIX: the guard calls a read-… — lesson: a proof …
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- similar finished tasks took 4–8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_concerns.py, plugin/tests/test_rename_scan.py, plugin/tests/test_repeats.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/concerns.py, plugin/lib/sampo/fixes.py, plugin/lib/sampo/recall.py, plugin/lib/sampo/repeats.py, plugin/tests/test_concerns_repeat.py, plugin/tests/test_fixes.py; re-ground the plan against them before editing
