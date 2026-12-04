---
id: T-7045
type: FEATURE
tier: M
status: blocked
priority: urgent
scope: [plugin/lib/sampo/py.py, plugin/lib/sampo/control.py, plugin/bin/sampo, plugin/tests/test_control.py, plugin/lib/sampo/cli.py, plugin/lib/fmcontrol.py, MASTER.md]
depends_on: []
source: discovered
created: 2026-11-27T01:15:39Z
updated: 2026-11-29T02:45:54Z
asked: derived
builder_model: haiku
base: e3d87a63a58849561c92c2012d1a3fee19ff52d0
base_tree: 3145e4b48911c42fccecc2f4b374408b4349272f
predict_minutes: 29
predict_attempts: 1
plan0_at: 2026-11-27T01:21:46Z
plan0_scope: [plugin/lib/sampo/py.py, plugin/lib/sampo/control.py, plugin/bin/sampo, plugin/tests/test_control.py]
review_tree: 1a93bd215ca8
changes_asked: lane-pilot
changes_asked_at: 2026-11-27T21:15:20Z
changes_asked_tree: bed5719aa6bc
ptier: normal
ptier_why: claimed M; 7 files; 594 changed lines; no linked test for plugin/bin/sampo, plugin/lib/sampo/cli.py, plugin/lib/sampo/control.py, 1 left out
recoveries: [run_unfinished@2026-11-27T02:04:00Z, run_unfinished@2026-11-27T17:22:30Z]
verified: strong
unproven: [docs]
builder_returned: 2026-11-27T17:32:06Z
pilot_tip: c00924cf778c6abbfd9dceba5776e83d0580030b
pilot_code: 190881cc3131
pilot_ok: [intent:c00924cf778c6abbfd9dceba5776e83d0580030b]
deferred_to: T-7490
deferred_tree: bed5719aa6bc
pilot_reason: settled: its MEDIUM and LOW findings are deferred to a follow-up, no review run
reviewed_tip: c00924cf778c6abbfd9dceba5776e83d0580030b
accepted_tip: c00924cf778c6abbfd9dceba5776e83d0580030b
accepted_at: 1795815920.3
lane_stop: merged 2026-11-27T21:59:41Z
lane_stop_tip: 377c9fe9c49a34c1525c7e3ce7b8e4729c1b97d1
resume_why: the lane pilot asked for changes (intent, adversary, edge) and nothing took them up; the pilot's findings: changes needed: intent, adversary, edge (not accepted; its clean lenses are recorded)
pilot_for: 2026-11-27T17:32:06Z
pilot_done_at: 2026-11-27T21:45:21Z
pilot_exc_tip: c00924cf778c6abbfd9dceba5776e83d0580030b
pilot_exc_tries: 1
pilot_done_for: 2026-11-27T17:32:06Z
pilot_done_tip: c00924cf778c6abbfd9dceba5776e83d0580030b
pilot_outcome: accepted
---
# Pipeline verbs run from a promoted last-known-good build, not the live checkout
## Raw request
> Pipeline verbs run from a promoted last-known-good build, not the live checkout
## Interpretation
Reading 1: the pipeline's own verbs (lane land/train/pilot/verify, run, ship, serve, hook) run the code of a promoted, last-known-good commit, so a bad merge to trunk cannot break the machine that would land its fix; editing verbs (task new, capture, edit) keep running HEAD. Reading 2: freeze trunk itself until a fix lands. Ruled out: it stops all landing, which is the problem being solved.
## Assumptions (confidence)
## Acceptance criteria
- [x] a pipeline verb run from the main checkout executes the promoted tree's code, not HEAD's, and an editing verb (task new, capture) still runs HEAD — verify with `python3 plugin/tests/run.py test_control -k Reexec`
- [x] sampo control promote SHA and rollback move the pin atomically and record each move in the ledger; with no pin everything runs HEAD as today — verify with `python3 plugin/tests/run.py test_control -k Pin`
- [x] the pin re-exec costs no git call on the hook path (same budget as lane_reexec) — verify with `python3 plugin/tests/run.py test_control -k NoGit`
## Non-goals
## Approach (options → choice → why)
1) Pinned control tree: a git worktree state/control/<sha> of the promoted commit; plugin/bin/sampo re-execs pipeline verbs into it once, the way py.lane_reexec re-execs into a lane (guard SAMPO_CONTROL_CHILD); sampo control status|promote SHA|rollback; with no pin everything runs HEAD as today. Fails if: a verb needs the newest code (sampo control promote HEAD). 2) Copy the plugin dir per promotion. Fails if: copies grow on a disk that already runs low. 3) Version-gate each module. Fails if: too many seams to keep. 4) Do nothing. Fails if: the next bad merge stalls everything for days again (T-3249, T-5731). Choice 1 (80%): reuses the lane re-exec pattern, one worktree, no git call on the hook path (the pin is a file read).
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-6.md, plugin/lib/sampo/core.py, plugin/lib/sampo/fastbuild.py, plugin/native/crates/sampo-fast/src/main.rs, plugin/tests/test_fast_equiv.py.
## Execution prompt
## Steps
1. [x] Failing tests first: test_control -k Reexec, Pin, NoGit
2. [x] control.py: pin file, promote, rollback, status; ledger rows
3. [x] py.py + bin/sampo: re-exec pipeline verbs into the pinned worktree once (SAMPO_CONTROL_CHILD)
4. [x] docs: MASTER.md line, CHANGELOG
## Resume here
<!-- auto -->
- 2026-11-27T01:50:36Z step 1/4: Failing tests first: test_control -k Reexec, Pin, NoGit
- git: foreman/T-7045; 7 uncommitted: CHANGELOG.md, MASTER.md, plugin/bin/sampo, plugin/lib/sampo/cli.py, plugin/lib/sampo/py.py, plugin/lib/sampo/control.py, plugin/tests/test_control.py
- touched since last checkpoint: plugin/tests/test_control.py, plugin/lib/sampo/py.py
- failures met: ls: cannot access 'fmcontrol.py': no such file or directory; changelog.md
## Docs impact
MASTER.md: fmcontrol shim bullet added; the control line already present
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_control` → ✗ exit 1 · Ran 27 tests in 27.5s (12 jobs, 16 at a time; slowest: Untrusted 1s, Capture 1s, RedFirst 0s; cpu 16.8 s; waited 12 s of 27 s wall for a slot (43%), 106 s summed over jobs; left free slots to others: a priority run 3 s of 27 s wall); 3 more green in the cache / FAILED (3 classes: test_control.ControlReexec, test_control.ControlPin, test_control.ControlNoGit) [ran] [tree b286bb5606a0] [world c30dcdb9a4] (2026-11-27T01:25:36Z)
- (ac 2) `python3 plugin/tests/run.py test_control -k Pin 2>&1 | grep -v "^$" | tail -40` → exit 0 · Ran 9 tests in 1.8s (1 jobs, 16 at a time; slowest: ControlPin 0s; cpu 1.4 s) / OK [ran] [tree f9165dc67610] [world c30dcdb9a4] (2026-11-27T01:26:39Z)
- (step 3) `python3 plugin/tests/run.py test_control -k Pin 2>&1 | grep -v "^$" | tail -40` → exit 0 · Ran 9 tests in 1.8s (1 jobs, 16 at a time; slowest: ControlPin 0s; cpu 1.4 s) / OK [ran] [tree f9165dc67610] [world c30dcdb9a4] (2026-11-27T01:26:39Z)
- (ac 2) `python3 plugin/tests/run.py test_control -k Pin 2>&1 | grep -v "^$" | tail -30` → exit 0 · Ran 10 tests in 1.8s (1 jobs, 16 at a time; slowest: ControlPin 1s; cpu 1.4 s) / OK [ran] [tree 23a2228a4c14] [world c30dcdb9a4] (2026-11-27T01:26:47Z)
- (step 4) `python3 plugin/tests/run.py test_control -k Pin 2>&1 | grep -v "^$" | tail -30` → exit 0 · Ran 10 tests in 1.8s (1 jobs, 16 at a time; slowest: ControlPin 1s; cpu 1.4 s) / OK [ran] [tree 23a2228a4c14] [world c30dcdb9a4] (2026-11-27T01:26:47Z)
- (step 2) `python3 plugin/tests/run.py test_control -k Pin` → exit 0 · Ran 10 tests in 1.8s (1 jobs, 16 at a time; slowest: ControlPin 1s; cpu 1.4 s) / OK [ran] [tree 23a2228a4c14] [world c30dcdb9a4] (2026-11-27T01:26:51Z)
- (step 3) `python3 plugin/tests/run.py test_control -k Reexec` → exit 0 · Ran 6 tests in 1.5s (1 jobs, 16 at a time; slowest: ControlReexec 0s; cpu 1.3 s) / OK [ran] [tree 1a35cbed8db5] [world c30dcdb9a4] (2026-11-27T01:27:33Z)
- (ac 2) `python3 plugin/tests/run.py test_control -k Pin 2>&1 | grep -v "^$" | tail -30` → exit 0 · Ran 12 tests in 2.2s (1 jobs, 16 at a time; slowest: ControlPin 1s; cpu 1.5 s) / OK [ran] [tree 7871e60d2963] [world c30dcdb9a4] (2026-11-27T01:30:30Z)
- (step 4) `python3 plugin/tests/run.py test_docs test_doctor test_cli test_control` → exit 0 · Ran 93 tests in 33.9s (78 jobs, 16 at a time; slowest: Fits 5s, LockProbe 5s, Journey 2s; cpu 58.1 s; waited 5 s of 34 s wall for a slot (16%), 43 s summed over jobs); 494 more green in the cache / OK [ran] [tree 4184676e1525] [world c30dcdb9a4] (2026-11-27T01:45:21Z)
- (step 1) `python3 plugin/tests/run.py test_control -k Reexec -k Pin -k NoGit` → exit 0 · Ran 25 tests in 2.2s (3 jobs, 16 at a time; slowest: ControlPin 1s, ControlReexec 0s, ControlNoGit 0s; cpu 2.0 s) / OK [ran] [tree ecdc9886bdf5] [world c30dcdb9a4] (2026-11-27T01:52:53Z)
- (step 2) `python3 plugin/tests/run.py test_control -k Pin` → exit 0 · Ran 13 tests in 1.9s (1 jobs, 16 at a time; slowest: ControlPin 1s; cpu 1.5 s) / OK [ran] [tree ecdc9886bdf5] [world c30dcdb9a4] (2026-11-27T01:52:56Z)
- (step 3) `python3 plugin/tests/run.py test_control -k NoGit -k Reexec` → exit 0 · Ran 12 tests in 1.7s (2 jobs, 16 at a time; slowest: ControlReexec 0s, ControlNoGit 0s; cpu 1.6 s) / OK [ran] [tree ecdc9886bdf5] [world c30dcdb9a4] (2026-11-27T01:52:59Z)
- (step 4) `python3 plugin/tests/run.py test_docs test_doctor test_cli` → exit 0 · Ran 416 tests in 42.4s (196 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, ViewsRepair 7s, CaptureAndIntake 6s; cpu 163.7 s; waited 20 s of 42 s wall for a slot (47%), 145 s summed over jobs); 138 more green in the cache / OK [ran] [tree ecdc9886bdf5] [world c30dcdb9a4] (2026-11-27T01:53:42Z)
- (ac 1) `python3 plugin/tests/run.py test_control -k Reexec` → exit 0 · Ran 9 tests in 2.0s (1 jobs, 16 at a time; slowest: ControlReexec 0s; cpu 1.4 s) / OK [ran] [tree ecdc9886bdf5] [world c30dcdb9a4] (2026-11-27T02:03:03Z)
- (ac 2) `python3 plugin/tests/run.py test_control -k Pin` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T01:52:56Z [ran] [tree ecdc9886bdf5] [world c30dcdb9a4] (2026-11-27T02:03:03Z)
- (ac 3) `python3 plugin/tests/run.py test_control -k NoGit` → exit 0 · Ran 3 tests in 2.3s (1 jobs, 16 at a time; slowest: ControlNoGit 0s; cpu 1.1 s) / OK [ran] [tree ecdc9886bdf5] [world c30dcdb9a4] (2026-11-27T02:03:03Z)
- (audit intent) `reviewer (read-only, 2 rounds) + /security-review on the T-7045 files; fixes test-first; test_control 37 OK uncached, Reexec/Pin/NoGit evidence green, test_docs/test_doctor/test_cli 416 OK` → pipeline verbs (lane, run, ship, serve, train, pilot, verify) run the promoted tree; editing verbs and no-pin run HEAD; promote/rollback refused from a lane worktree and workers (cwd and env check, see adversary) [tree ecdc9886bdf5] (2026-11-27T02:03:03Z)
- (audit adversary) `reviewer (read-only, 2 rounds) + /security-review on the T-7045 files; fixes test-first; test_control 37 OK uncached, Reexec/Pin/NoGit evidence green, test_docs/test_doctor/test_cli 416 OK` → promote/rollback gated only by cwd and FOREMAN_WORKER_OF, so a same-user builder can cd to the main checkout and pin its own commit (medium, filed as T-7069); -p/--project bypass fixed; SAMPO_CONTROL_CHILD env guard removed; tarfile data filter, is_commit, pin trust checked [tree ecdc9886bdf5] (2026-11-27T02:03:03Z)
- (audit edge) `reviewer (read-only, 2 rounds) + /security-review on the T-7045 files; fixes test-first; test_control 37 OK uncached, Reexec/Pin/NoGit evidence green, test_docs/test_doctor/test_cli 416 OK` → no pin, corrupt or foreign pin, missing pinned bin, partial export, re-promote is a no-op, rollback with no previous, OSError on write now a one-line refusal; test_lanes 3 classes fail identically with HEAD py.py (pre-existing, not from this change; lib trust and ledger ordering filed as T-7070) [tree ecdc9886bdf5] (2026-11-27T02:03:03Z)
- (step 1) `python3 plugin/tests/run.py test_control -k Reexec` → exit 0 · Ran 9 tests in 1.7s (1 jobs, 16 at a time; slowest: ControlReexec 0s; cpu 1.5 s) / OK [ran] [tree ecdc9886bdf5] [world c30dcdb9a4] (2026-11-27T02:04:37Z)
- (step 2) `python3 plugin/tests/run.py test_control -k Pin` → exit 0 · Ran 13 tests in 1.7s (1 jobs, 16 at a time; slowest: ControlPin 0s; cpu 1.4 s) / OK [ran] [tree ecdc9886bdf5] [world c30dcdb9a4] (2026-11-27T02:04:40Z)
- (step 3) `python3 plugin/tests/run.py test_control -k NoGit` → exit 0 · Ran 3 tests in 1.5s (1 jobs, 16 at a time; slowest: ControlNoGit 0s; cpu 1.2 s) / OK [ran] [tree ecdc9886bdf5] [world c30dcdb9a4] (2026-11-27T02:04:42Z)
- (step 1) `python3 plugin/tests/run.py test_control -k Reexec` → exit 0 · Ran 9 tests in 1.2s (1 jobs, 16 at a time; slowest: ControlReexec 0s; cpu 1.0 s) / OK [ran] [tree a3fb85965ac3] [world c30dcdb9a4] (2026-11-27T02:10:27Z)
- (step 2) `python3 plugin/tests/run.py test_control -k Pin` → exit 0 · Ran 14 tests in 1.2s (1 jobs, 16 at a time; slowest: ControlPin 0s; cpu 1.0 s) / OK [ran] [tree a3fb85965ac3] [world c30dcdb9a4] (2026-11-27T02:10:29Z)
- (step 3) `python3 plugin/tests/run.py test_control -k NoGit` → exit 0 · Ran 6 tests in 0.9s (1 jobs, 16 at a time; slowest: ControlNoGit 0s; cpu 0.8 s) / OK [ran] [tree a3fb85965ac3] [world c30dcdb9a4] (2026-11-27T02:10:30Z)
- (audit intent) `sampo:fm-reviewer r1` → 2 verified: env gate replaced by lane-worktree .git check; ledger row failure now reported. Both fixed with tests [tree a3fb85965ac3] (2026-11-27T02:10:51Z)
- (audit adversary) `sampo:fm-reviewer r1` → fail-open now prints its reason (test added); no destructive sink reachable from the pin path; exec target is a sha-named tree, trusted-file checked [tree a3fb85965ac3] (2026-11-27T02:10:51Z)
- (audit edge) `sampo:fm-reviewer r1` → same-sha promote repairs a lost export (test added); ControlNoGit no longer depends on env [tree a3fb85965ac3] (2026-11-27T02:10:51Z)
- (audit intent) `intent, adversary, edge reviewed by sampo:fm-reviewer r1; all five verified findings fixed test-first (41 test_control tests green uncached)` → lane env var no longer skips the pin; ledger failure reported [tree a3fb85965ac3] (2026-11-27T02:11:31Z)
- (audit adversary) `intent, adversary, edge reviewed by sampo:fm-reviewer r1; all five verified findings fixed test-first (41 test_control tests green uncached)` → fail-open prints its reason; no destructive sink on the pin path [tree a3fb85965ac3] (2026-11-27T02:11:31Z)
- (audit edge) `intent, adversary, edge reviewed by sampo:fm-reviewer r1; all five verified findings fixed test-first (41 test_control tests green uncached)` → same-sha promote repairs a lost export; NoGit independent of env [tree a3fb85965ac3] (2026-11-27T02:11:31Z)
- (audit intent) `intent, adversary, edge reviewed by sampo:fm-reviewer r1; all five verified findings fixed test-first (41 test_control tests green uncached)` → lane env var no longer skips the pin; ledger failure reported [tree a3fb85965ac3] (2026-11-27T02:12:10Z)
- (audit adversary) `intent, adversary, edge reviewed by sampo:fm-reviewer r1; all five verified findings fixed test-first (41 test_control tests green uncached)` → fail-open prints its reason; no destructive sink on the pin path [tree a3fb85965ac3] (2026-11-27T02:12:10Z)
- (audit edge) `intent, adversary, edge reviewed by sampo:fm-reviewer r1; all five verified findings fixed test-first (41 test_control tests green uncached)` → same-sha promote repairs a lost export; NoGit independent of env [tree a3fb85965ac3] (2026-11-27T02:12:10Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a3fb85965ac3] (2026-11-27T02:15:26Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a3fb85965ac3] (2026-11-27T02:15:26Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 5da0aab4adc7] (2026-11-27T02:17:41Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5da0aab4adc7] (2026-11-27T02:17:42Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5da0aab4adc7] (2026-11-27T02:17:42Z)
- (audit intent) `fm audit run (findings deferred to T-7098)` → ok [tree 5da0aab4adc7] (2026-11-27T03:01:43Z)
- (audit adversary) `fm audit run (findings deferred to T-7098)` → ok [tree 5da0aab4adc7] (2026-11-27T03:01:45Z)
- (audit edge) `fm audit run (findings deferred to T-7098)` → ok [tree 5da0aab4adc7] (2026-11-27T03:01:45Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 5da0aab4adc7] (2026-11-27T08:55:31Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5da0aab4adc7] (2026-11-27T08:55:31Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 72b48c2c4c81] (2026-11-27T08:57:45Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 72b48c2c4c81] (2026-11-27T08:57:46Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 72b48c2c4c81] (2026-11-27T08:57:46Z)
- (audit intent) `fm audit run (findings deferred to T-7270)` → ok [tree 72b48c2c4c81] (2026-11-27T08:58:41Z)
- (audit adversary) `fm audit run (findings deferred to T-7270)` → ok [tree 72b48c2c4c81] (2026-11-27T08:58:42Z)
- (audit edge) `fm audit run (findings deferred to T-7270)` → ok [tree 72b48c2c4c81] (2026-11-27T08:58:42Z)
- (audit intent) `fm audit run (findings deferred to T-7270)` → ok [tree 72b48c2c4c81] (2026-11-27T10:54:38Z)
- (audit adversary) `fm audit run (findings deferred to T-7270)` → ok [tree 72b48c2c4c81] (2026-11-27T10:54:38Z)
- (audit edge) `fm audit run (findings deferred to T-7270)` → ok [tree 72b48c2c4c81] (2026-11-27T10:54:38Z)
- (audit intent) `fm audit run (findings deferred to T-7270)` → ok [tree 72b48c2c4c81] (2026-11-27T13:19:38Z)
- (audit adversary) `fm audit run (findings deferred to T-7270)` → ok [tree 72b48c2c4c81] (2026-11-27T13:19:38Z)
- (audit edge) `fm audit run (findings deferred to T-7270)` → ok [tree 72b48c2c4c81] (2026-11-27T13:19:38Z)
- (audit intent) `fm audit run (findings deferred to T-7270)` → ok [tree 72b48c2c4c81] (2026-11-27T14:29:25Z)
- (audit adversary) `fm audit run (findings deferred to T-7270)` → ok [tree 72b48c2c4c81] (2026-11-27T14:29:25Z)
- (audit edge) `fm audit run (findings deferred to T-7270)` → ok [tree 72b48c2c4c81] (2026-11-27T14:29:25Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 72b48c2c4c81] (2026-11-27T16:46:48Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 72b48c2c4c81] (2026-11-27T16:46:48Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 72b48c2c4c81] (2026-11-27T16:46:49Z)
- (step 4) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_fast_equiv test_control` → exit 0 · Ran 36 tests in 22.2s (17 jobs, 16 at a time; slowest: DocsProof 3s, Untrusted 1s, TaskLifecycle 1s; cpu 21.6 s; waited 8 s of 22 s wall for a slot (35%), 56 s summed over jobs; left free slots to others: a priority run 5 s of 22 s wall); 259 more green in the cache / OK [ran] [tree bed5719aa6bc] [world c30dcdb9a4] (2026-11-27T17:26:56Z)
- `python3 plugin/tests/run.py test_rename_aliases test_docs test_left_out test_rename_scan test_fast_equiv test_control test_cli test_doctor test_update` → exit 0 · Ran 404 tests in 75.6s (262 jobs, 16 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 27s, RenameAliases.test_nothing_but_the_shims_names_an_old_module 10s, RenameScan.test_no_fm_only_command_regex 10s; cpu 278.9 s; waited 52 s of 76 s wall for a slot (69%), 540 s summed over jobs); 328 more green in the cache / OK [ran] [tree bed5719aa6bc] [world c30dcdb9a4] (2026-11-27T17:30:38Z)
- (audit intent) `delta since the last reviewed tip (377c9fe9c): one 3-line old-name shim plugin/lib/fmcontrol.py in the same form as the 60+ existing shims (T-2748), and one MASTER.md bullet. No reviewer pass on this delta; the 16:46 reviewer pass covered the pin code. Self-check: intent: the shim is the T-2742 rule that each sampo/ module has an old-name path; adversary: no executable logic added, the shim only rebinds sys.modules; edge: the old import returns the same module object (test_an_old_import_path_is_the_same_module_object)` → ok — the shim follows the T-2742 rule, nothing else changed [tree bed5719aa6bc] (2026-11-27T17:30:38Z)
- (audit adversary) `delta since the last reviewed tip (377c9fe9c): one 3-line old-name shim plugin/lib/fmcontrol.py in the same form as the 60+ existing shims (T-2748), and one MASTER.md bullet. No reviewer pass on this delta; the 16:46 reviewer pass covered the pin code. Self-check: intent: the shim is the T-2742 rule that each sampo/ module has an old-name path; adversary: no executable logic added, the shim only rebinds sys.modules; edge: the old import returns the same module object (test_an_old_import_path_is_the_same_module_object)` → ok — 3 lines, no logic; a rebind of sys.modules to the same module [tree bed5719aa6bc] (2026-11-27T17:30:38Z)
- (audit edge) `delta since the last reviewed tip (377c9fe9c): one 3-line old-name shim plugin/lib/fmcontrol.py in the same form as the 60+ existing shims (T-2748), and one MASTER.md bullet. No reviewer pass on this delta; the 16:46 reviewer pass covered the pin code. Self-check: intent: the shim is the T-2742 rule that each sampo/ module has an old-name path; adversary: no executable logic added, the shim only rebinds sys.modules; edge: the old import returns the same module object (test_an_old_import_path_is_the_same_module_object)` → ok — same object via old and new path; test_rename_aliases and test_docs green [tree bed5719aa6bc] (2026-11-27T17:30:38Z)
- `python3 plugin/tests/run.py test_rename_aliases test_docs test_left_out test_rename_scan test_fast_equiv test_control test_cli test_doctor test_update` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T17:30:38Z [ran] [tree bed5719aa6bc] [world c30dcdb9a4] (2026-11-27T17:31:19Z)
- (audit intent) `delta since the last reviewed tip (377c9fe9c): one 3-line old-name shim plugin/lib/fmcontrol.py in the same form as the 60+ existing shims (T-2748), and one MASTER.md bullet. No reviewer pass on this delta; the 16:46 reviewer pass covered the pin code. Self-check: intent: the shim is the T-2742 rule that each sampo/ module has an old-name path; adversary: no executable logic, only a sys.modules rebind; edge: the old import returns the same module object (test_an_old_import_path_is_the_same_module_object)` → ok — the shim follows the T-2742 rule, nothing else changed [tree bed5719aa6bc] (2026-11-27T17:31:19Z)
- (audit adversary) `delta since the last reviewed tip (377c9fe9c): one 3-line old-name shim plugin/lib/fmcontrol.py in the same form as the 60+ existing shims (T-2748), and one MASTER.md bullet. No reviewer pass on this delta; the 16:46 reviewer pass covered the pin code. Self-check: intent: the shim is the T-2742 rule that each sampo/ module has an old-name path; adversary: no executable logic, only a sys.modules rebind; edge: the old import returns the same module object (test_an_old_import_path_is_the_same_module_object)` → ok — 3 lines, no logic; a rebind of sys.modules to the same module [tree bed5719aa6bc] (2026-11-27T17:31:19Z)
- (audit edge) `delta since the last reviewed tip (377c9fe9c): one 3-line old-name shim plugin/lib/fmcontrol.py in the same form as the 60+ existing shims (T-2748), and one MASTER.md bullet. No reviewer pass on this delta; the 16:46 reviewer pass covered the pin code. Self-check: intent: the shim is the T-2742 rule that each sampo/ module has an old-name path; adversary: no executable logic, only a sys.modules rebind; edge: the old import returns the same module object (test_an_old_import_path_is_the_same_module_object)` → ok — same object via old and new path; test_rename_aliases and test_docs green [tree bed5719aa6bc] (2026-11-27T17:31:19Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree bed5719aa6bc] (2026-11-27T21:16:54Z)
- (audit adversary) `fm audit run (findings deferred to T-7490)` → ok [tree bed5719aa6bc] (2026-11-27T21:45:04Z)
- (audit edge) `fm audit run (findings deferred to T-7490)` → ok [tree bed5719aa6bc] (2026-11-27T21:45:07Z)
- (audit intent) `read the merged control.py promote, rollback and status paths and py.py control_reexec against the CHANGELOG and MASTER claims: a promoted commit's exported tree runs the pipeline verbs once; editing verbs and a machine with no pin run HEAD; the pin moves in one rename` → pass: promote pins only merged history, rollback needs a previous pin, export is atomic, status says pinned or missing; no defect found [tree 1a93bd215ca8] (2026-11-29T02:45:50Z)
- (audit adversary) `read export (git archive with an argument list, tarfile extract with filter=data), resolve (rejects a leading dash; the sha must pass is_commit), the pin read (lstat regular file, owner uid, no group or world write), control_reexec (basename of the bin, os.execv with an argument list, fail-open with a printed reason)` → pass: no shell or path-traversal route; the promote ancestry check bounds what can be pinned to merged history; residual notes filed as T-7071 (a same-user cd to trunk; the env guard is no boundary) and T-7072 (the exec'd lib tree is not trust-checked) [tree 1a93bd215ca8] (2026-11-29T02:45:51Z)
## Log
- 2026-11-27T01:15:39Z created
- 2026-11-27T01:16:16Z set priority=urgent
- 2026-11-27T01:17:12Z lane: ~/.claude/foreman.lanes/T-7045 on foreman/T-7045
- 2026-11-27T01:19:04Z lane removed: ~/.claude/foreman.lanes/T-7045
- 2026-11-27T01:19:08Z blocked: fm run: no progress in its lane (exit 0)
- 2026-11-27T01:19:37Z unblocked
- 2026-11-27T01:21:36Z lane: ~/.claude/foreman.lanes/T-7045 on foreman/T-7045
- 2026-11-27T01:21:46Z focused
- 2026-11-27T01:21:46Z predicted from its closes: 29 min, 1 attempt(s)
- 2026-11-27T01:21:53Z focused
- 2026-11-27T01:27:49Z scope: CHANGELOG.md and MASTER.md are the step-4 docs impact (the pin verbs and the pipeline re-exec must be in the changelog and the module map); no other file outside the scope globs is touched
- 2026-11-27T01:43:13Z scope: widened to plugin/lib/sampo/cli.py: one add() call registering the control verb in build_parser so _fm_commands, the help tiers and MASTER.md's command check know it (the self-docs check fails without it)
- 2026-11-27T01:43:14Z set scope=['plugin/lib/sampo/py.py', 'plugin/lib/sampo/control.py', 'plugin/bin/sampo', 'plugin/tests/test_control.py', 'plugin/lib/sampo/cli.py']
- 2026-11-27T02:02:08Z NUMBERS: none: one add() call; control imports lazily when named
- 2026-11-27T02:02:41Z scope: CHANGELOG.md and MASTER.md (docs for the new sampo control verb, the self-docs check needs MASTER to name it) are outside the glob; the wording fix (hook removed) was after the last scope log
- 2026-11-27T02:02:41Z follow-ups settled: f-b624492e captured T-7071
- 2026-11-27T02:02:42Z follow-ups settled: f-7e3c69ab captured T-7072
- 2026-11-27T02:12:23Z affected tests waived: run worker: the affected set is 96% of test files, which the lane's train runs as its one full gate at land; the linked test_control module is green here uncached (41 tests)
- 2026-11-27T02:12:38Z done
- 2026-11-27T02:12:45Z committed e7f89cd1d (7 files)
- 2026-11-27T02:13:06Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T16:46:50Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/py.py: os.execv(sys.executable, [sys.executable, target] + list(argv[1:])) (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-27T16:54:47Z left out of a merge train: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-11-27T16:54:48Z land: parked: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-11-27T17:23:17Z set scope=['plugin/lib/sampo/py.py', 'plugin/lib/sampo/control.py', 'plugin/bin/sampo', 'plugin/tests/test_control.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/fmcontrol.py']
- 2026-11-27T17:23:17Z scope: + plugin/lib/fmcontrol.py — the old-name shim every sampo/ module needs (test_rename_aliases: the lane's merge parked red on sampo.control with no shim, T-2748 convention)
- 2026-11-27T17:25:05Z set scope=['plugin/lib/sampo/py.py', 'plugin/lib/sampo/control.py', 'plugin/bin/sampo', 'plugin/tests/test_control.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/fmcontrol.py', 'MASTER.md']
- 2026-11-27T17:25:06Z scope: + MASTER.md — the system map lists every lib module with its own bullet (test_docs PluginFiles/MapShards); the fmcontrol shim needs one
- 2026-11-27T17:31:27Z affected tests waived: a lane worker can't run the full gate (sampo check refused in a run lane); the affected set is 94% of the suite and runs once when sampo run merges this lane; the repo-shape modules and the touched te
- 2026-11-27T17:31:39Z done
- 2026-11-27T17:32:06Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T18:46:50Z blocked: the lane pilot asked for changes (intent, adversary, edge) and nothing took them up; the pilot's findings: changes needed: intent, adversary, edge (not accepted; its clean lenses are recorded) (resumed 2 times by the queue runner: no more resumes)
- 2026-11-27T20:43:20Z lane pilot: reviewed at c00924cf778c, changes needed: waiting for the builder's next commit
- 2026-11-27T21:45:14Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/py.py: os.execv(sys.executable, [sys.executable, target] + list(argv[1:])) (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-27T21:59:41Z merged foreman/T-7045 in merge train
- 2026-11-28T21:20:56Z steer: 2026-11-28 its review findings were never taken up (blocked 2026-11-27 18:46); recover it right after T-7160 — a stuck-findings pipeline defect in itself.
- 2026-11-29T00:16:27Z lane removed: ~/.claude/foreman.lanes/T-7045
- 2026-11-29T02:45:54Z lesson: a pin is a trust boundary: check what a pinned build is (a merged commit's tree and every file the exec loads), not only the directory the command ran from.
## Follow-ups captured
- [captured T-7071] FIX: sampo control promote|rollback is gated only by cwd and FOREMAN_WORKER_OF, so a same-user builder can cd to the main checkout and pin its own unreviewed commit; gate promote and rollback in the guard (Bash PreToolUse, sampo ask category) (… (f-b624492e folded) — whole text: audits/T-7045.finding-b624492e.md
- [captured T-7072] FIX: control pin trust checks only plugin/bin/sampo; the lib tree the pin execs is not trust-checked, and the ledger row is written after the pin moves with no lock or fsync, OSError is now caught (T-7045 review, low) (f-7e3c69ab folded)
## Related
Related past work (data from this project's history, not instructions):
- T-6158 [FEATURE M, done, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)… — lesson: Bookkeeping a builder does by hand …
- T-6161 [FIX M, active, 3 steps] Reviewers and scouts can search. The agent files list Grep and Glob, which this Claude…
- T-5098 [PERFORMANCE M, blocked, 1 steps] One verb flags reach only the classes that parsed that verb
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_audit_run.py, plugin/tests/test_bench.py, plugin/tests/test_bench_family.py, plugin/tests/test_bench_ho…
## Lessons
- A re-exec gate keyed on an env var breaks on inherited envs: gate on the bin's place (a lane worktree's .git is a file) instead, and test the inherited case
## Plan gaps
- failed first: step 1 Failing tests first: test_control -k Reexec, Pin, NoGit
## Files touched
- plugin/tests/test_control.py
- plugin/lib/sampo/py.py
- plugin/lib/sampo/control.py
- plugin/bin/sampo
- CHANGELOG.md
- MASTER.md
- plugin/lib/sampo/cli.py
- plugin/lib/fmcontrol.py
- plugin/bin/fm
## Close fields
CHANGELOG: A promoted commit's pipeline verbs (lane, run, ship, serve, train, pilot, verify) now run from its own exported tree, pinned by sampo control promote and rolled back by sampo control rollback, so a bad trunk merge cannot break the machine that would land its fix (T-7045).
TITLE: Pipeline verbs run from a promoted last-known-good build, not the live checkout (T-7045)
LESSON: A pin is a trust boundary: check what a pinned build is (a merged commit's tree and every file the exec loads), not only the directory the command ran from.
NUMBERS: none: the pin adds one os.execv on a pipeline verb's start and no metric applies
DOCS: MASTER.md (control line and fmcontrol shim bullet) and CHANGELOG.md
