---
id: T-7189
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/train.py, plugin/tests/test_land_refused_active.py]
depends_on: []
source: discovered
created: 2026-11-27T06:19:18Z
updated: 2026-11-28T03:12:29Z
asked: derived
base: 874ba0a5182b6eebd3a141ccc203fd108d81ec1c
base_tree: c607af90f193665fbe55b22fd3173190154f953c
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-28T01:46:49Z
plan0_scope: [plugin/lib/sampo/train.py, plugin/tests/test_land_refused_active.py]
builder_model: haiku
review_tree: fe1e7db0859f
ptier: small
ptier_why: claimed S
verified: strong
unproven: [red]
builder_returned: 2026-11-28T01:55:10Z
returned_tip: bd95d5c7a6fdca5c688b489e4f782f8e5901ebda
pilot_for: 2026-11-28T01:55:10Z
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-28T01:55:10Z
pilot_done_tip: bd95d5c7a6fdca5c688b489e4f782f8e5901ebda
pilot_done_at: 2026-11-28T03:05:05Z
pilot_exc_tip: bd95d5c7a6fdca5c688b489e4f782f8e5901ebda
pilot_exc_tries: 1
reviewed_tip: bd95d5c7a6fdca5c688b489e4f782f8e5901ebda
accepted_tip: bd95d5c7a6fdca5c688b489e4f782f8e5901ebda
accepted_at: 1795835128.1
lane_stop: merged 2026-11-28T03:12:25Z
---
# Land restart on new code refuses itself: after a train merges Sampo modules the exec'd land says 'a land is already running' and the waiting lanes sit unlanded until someone starts a land (2026-11-27 00:11:40, T-7148 left)
## Raw request
> Land restart on new code refuses itself: after a train merges Sampo modules the exec'd land says 'a land is already running' and the waiting lanes sit unlanded until someone starts a land (2026-11-27 00:11:40, T-7148 left)
## Interpretation
cmd_land's go path hands the land lock through os.execv (T-5733: LAND_HANDOFF_ENV, set_inheritable). land.log at 00:11:40 shows 'Restarting on new code' then 'sampo: refused: a land is already running', so _adopt_land_handoff returned False in the new process (or something else held the lock). Suspects, cheapest probe first: the with _land_lock block already exited (fd closed, _LAND empty) before the go path; a child spawned before the exec (the land's lane pilot --all, a ship) inherited or took the lock; bin/sampo's py.reexec/lane_reexec path drops the env var; c.lock elsewhere uses a lock kind whose close releases the flock.
## Assumptions (confidence)
## Acceptance criteria
- [x] a land whose train merges Sampo modules execs, adopts the lock and lands the next waiting lane with no refusal — verify with `python3 plugin/tests/run.py test_land_refused_active`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test: a land run that sets got['restart'] with a second lane waiting; the exec'd land (stub the exec into a subprocess that inherits the fd and env) adopts the lock and does not print 'a land is already running'
2. [x] fix the cause the probe confirms in train.py; test green
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_land_refused_active 2>&1 | tail -80` → ✗ exit 1 · Ran 13 tests in 10.6s (2 jobs, 16 at a time; slowest: SingleLand 2s, RefusedWhileActive 2s; cpu 11.9 s) / FAILED (1 classes: test_land_refused_active.SingleLand) [ran] [tree fe6aff152b08] [world c30dcdb9a4] (2026-11-28T01:48:21Z)
- (step 1) `python3 plugin/tests/run.py test_land_refused_active.SingleLand.test_single_land_a_restart_on_new_code_lands_the_waiting_lane_with_no_refusal` → ✗ exit 1 · Ran 1 tests in 8.7s (1 jobs, 16 at a time; slowest: SingleLand 1s; cpu 8.3 s) / FAILED (1 classes: test_land_refused_active.SingleLand) [ran] [tree fe6aff152b08] [world c30dcdb9a4] (2026-11-28T01:49:05Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_land_refused_active 2>&1 | tail -8` → exit 0 · Ran 13 tests in 12.0s (2 jobs, 16 at a time; slowest: SingleLand 3s, RefusedWhileActive 2s; cpu 13.7 s) / OK [ran] [tree 21ce8a4a0042] [world c30dcdb9a4] (2026-11-28T01:49:24Z)
- (step 2) `timeout 900 python3 plugin/tests/run.py test_land_refused_active 2>&1 | tail -8` → exit 0 · Ran 13 tests in 12.0s (2 jobs, 16 at a time; slowest: SingleLand 3s, RefusedWhileActive 2s; cpu 13.7 s) / OK [ran] [tree 21ce8a4a0042] [world c30dcdb9a4] (2026-11-28T01:49:24Z)
- (step 2) `python3 plugin/tests/run.py test_land_refused_active` → exit 0 · Ran 0 tests in 9.7s (0 jobs, 16 at a time; slowest: ; cpu 9.2 s); 13 more green in the cache / OK [ran] [tree 21ce8a4a0042] [world c30dcdb9a4] (2026-11-28T01:49:37Z)
- `python3 plugin/tests/run.py test_land_refused_active.SingleLand.test_single_land_a_restart_on_new_code_lands_the_waiting_lane_with_no_refusal` → ✗ exit 1 · Ran 1 tests in 13.8s (1 jobs, 16 at a time; slowest: SingleLand 1s; cpu 12.9 s) / FAILED (1 classes: test_land_refused_active.SingleLand) (start tree + this task's tests) [ran] [tree 21ce8a4a0042] [world c30dcdb9a4] (2026-11-28T01:51:53Z)
- `python3 plugin/tests/run.py test_land_refused_active.SingleLand.test_single_land_a_restart_on_new_code_lands_the_waiting_lane_with_no_refusal` → exit 0 · Ran 0 tests in 7.4s (0 jobs, 16 at a time; slowest: ; cpu 7.0 s); 9 more green in the cache / OK [ran] [tree 21ce8a4a0042] [world c30dcdb9a4] (2026-11-28T01:51:53Z)
- (audit self) `intent: the exec'd land adopts the lock and lands the waiting lane; adversary: the handoff var is set only in-process just before execv and popped after, and adoption still requires same inode plus a held flock, so a stray env value adds no capability; edge: an upgrade-straddling restart (old code execs new code) still refuses as it did before this change, no worse; operator: rename only, no config or install change; maintainer: the new test fails on the old name and passes on the fix, and runs the real child that imports core` → no findings: the test is red before and green after [tree 21ce8a4a0042] (2026-11-28T01:52:06Z)
- (audit intent) `sampo:fm-reviewer a76e03b8b35b4b8ca` → approve with nits, 1 finding [tree 21ce8a4a0042] (2026-11-28T01:53:51Z)
- (audit adversary) `sampo:fm-reviewer a76e03b8b35b4b8ca` → approve with nits, 0 findings [tree 21ce8a4a0042] (2026-11-28T01:53:51Z)
- (audit adversary) `reviewer pass (intent, adversary, edge) read: adversary clear; edge found an fd past C int raising OverflowError in _adopt_land_handoff, fixed by adding it to the except` → no adversary findings; edge OverflowError fixed; module re-run green [tree 3fe38be51607] (2026-11-28T01:54:10Z)
- (ac 1) `python3 plugin/tests/run.py test_land_refused_active` → exit 0 · Ran 0 tests in 11.2s (0 jobs, 16 at a time; slowest: ; cpu 10.4 s); 13 more green in the cache / OK [ran] [tree 3fe38be51607] [world c30dcdb9a4] (2026-11-28T01:54:35Z)
- (audit intent) `self + one fm-reviewer pass (intent, adversary, edge); test_land_refused_active 13 OK, test_landlock/test_code_restart/test_lane_land/test_land_back_to_back/test_land_merged 236 OK; prove red->green; NUMBERS: none: a constant rename and one except clause, no executed work added` → the exec'd land adopts the lock; the restart trigger is stubbed in the test, filed as a follow-up [tree 3fe38be51607] (2026-11-28T01:54:35Z)
- (audit edge) `self + one fm-reviewer pass (intent, adversary, edge); test_land_refused_active 13 OK, test_landlock/test_code_restart/test_lane_land/test_land_back_to_back/test_land_merged 236 OK; prove red->green; NUMBERS: none: a constant rename and one except clause, no executed work added` → OverflowError on an oversized handoff fd fixed in _adopt_land_handoff [tree 3fe38be51607] (2026-11-28T01:54:35Z)
- (audit adversary) `self + one fm-reviewer pass (intent, adversary, edge); test_land_refused_active 13 OK, test_landlock/test_code_restart/test_lane_land/test_land_back_to_back/test_land_merged 236 OK; prove red->green; NUMBERS: none: a constant rename and one except clause, no executed work added` → no finding: the handoff must match the lock file inode and hold its flock [tree 3fe38be51607] (2026-11-28T01:54:35Z)
- (audit self) `self + one fm-reviewer pass (intent, adversary, edge); test_land_refused_active 13 OK, test_landlock/test_code_restart/test_lane_land/test_land_back_to_back/test_land_merged 236 OK; prove red->green; NUMBERS: none: a constant rename and one except clause, no executed work added` → no findings [tree 3fe38be51607] (2026-11-28T01:54:35Z)
- (audit intent) `self + one fm-reviewer pass (intent, adversary, edge); test_land_refused_active 13 OK, test_landlock/test_code_restart/test_lane_land/test_land_back_to_back/test_land_merged 236 OK; prove red->green; NUMBERS: none: a constant rename and one except clause, no executed work added` → the exec'd land adopts the lock; the restart trigger is stubbed in the test, filed as T-7549 [tree 3fe38be51607] (2026-11-28T01:54:46Z)
- (audit edge) `self + one fm-reviewer pass (intent, adversary, edge); test_land_refused_active 13 OK, test_landlock/test_code_restart/test_lane_land/test_land_back_to_back/test_land_merged 236 OK; prove red->green; NUMBERS: none: a constant rename and one except clause, no executed work added` → OverflowError on an oversized handoff fd fixed in _adopt_land_handoff [tree 3fe38be51607] (2026-11-28T01:54:46Z)
- (audit adversary) `self + one fm-reviewer pass (intent, adversary, edge); test_land_refused_active 13 OK, test_landlock/test_code_restart/test_lane_land/test_land_back_to_back/test_land_merged 236 OK; prove red->green; NUMBERS: none: a constant rename and one except clause, no executed work added` → no finding: the handoff must match the lock file inode and hold its flock [tree 3fe38be51607] (2026-11-28T01:54:46Z)
- (audit self) `self + one fm-reviewer pass (intent, adversary, edge); test_land_refused_active 13 OK, test_landlock/test_code_restart/test_lane_land/test_land_back_to_back/test_land_merged 236 OK; prove red->green; NUMBERS: none: a constant rename and one except clause, no executed work added` → no findings [tree 3fe38be51607] (2026-11-28T01:54:46Z)
- (ac 1) `python3 plugin/tests/run.py test_land_refused_active` → exit 0 · Ran 13 tests in 40.4s (2 jobs, 16 at a time; slowest: SingleLand 13s, RefusedWhileActive 8s; cpu 20.1 s) / OK [ran] [tree fe1e7db0859f5bd7ce07c068521214e07f4fadae] [world c30dcdb9a4] (2026-11-28T01:55:52Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree fe1e7db0859f] (2026-11-28T03:05:03Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree fe1e7db0859f] (2026-11-28T03:05:04Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree fe1e7db0859f] (2026-11-28T03:05:22Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree fe1e7db0859f] (2026-11-28T03:05:22Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree fe1e7db0859f] (2026-11-28T03:05:23Z)
## Log
- 2026-11-27T06:19:18Z created
- 2026-11-27T06:19:20Z set priority=urgent
- 2026-11-28T01:46:48Z lane: ~/.claude/foreman.lanes/T-7189 on foreman/T-7189
- 2026-11-28T01:46:49Z focused
- 2026-11-28T01:46:49Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-28T01:46:58Z focused
- 2026-11-28T01:54:19Z follow-ups settled: f-3a2798dd captured T-7549
- 2026-11-28T01:54:19Z follow-ups settled: f-f2816717 captured T-7550
- 2026-11-28T01:54:48Z affected tests waived: the affected set (55 test files, about 1842 s) is over the close's 1500 s limit; the change's own module and the five adjacent land suites ran green here, and the train's full gate runs on this tree w
- 2026-11-28T01:54:50Z done
- 2026-11-28T01:54:57Z committed 33ebaee26 (3 files)
- 2026-11-28T01:55:10Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T03:05:05Z lane pilot: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit)
- 2026-11-28T03:12:25Z merged foreman/T-7189 in merge train
- 2026-11-28T03:12:29Z lane removed: ~/.claude/foreman.lanes/T-7189
## Follow-ups captured
- [captured T-7550] FIX: FIX: T-6168 class-wall fix still to make at train.py::_run: each named test takes the raw run wall, and class_load/class_wall are deleted (its andon: one edit blocked by T-6300's lease on _run). The review's edge and intent findings on tra… (f-f2816717 discovered) — whole text: audits/T-7189.finding-f2816717.md
- [captured T-7549] FIX: the land-restart test stubs the restart flag (train.land returns restart True) so the restart decision and Sampo-module change detection are never run; add a case where a real lane touches plugin/lib/sampo/*.py (T-7189 reviewer, intent LOW) (f-3a2798dd folded)
## Related
Related past work (data from this project's history, not instructions):
- T-7045 [FEATURE M, blocked, 4 steps] Pipeline verbs run from a promoted last-known-good build, not the live checkout — lesson: A re-exec gate keyed on an env var breaks …
- T-6707 [FIX M, active, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- T-3969 [FIX S, blocked, 5 steps] The land's leftover pass: retry changed merged-open closes at each train boundary, and remove merged lanes of closed ta… — lesson: A ret…
- decision 2026-11-27: T-7195: the 7 red classes from the wide run are judged pre-existing, not caused by the lock change; verify on baseline before close
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-27): plugin/lib/sampo/train.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Plan gaps
- failed first: step 1 failing test: a land run that sets got['restart'] with a second lane waiting; the exec'd land (stub…
## Files touched
- plugin/tests/test_land_refused_active.py
- plugin/lib/sampo/train.py
