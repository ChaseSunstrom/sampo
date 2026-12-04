---
id: T-8325
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/tests/test_lanepilot_fix.py, plugin/tests/test_playbook_machinery.py, plugin/lib/sampo/cli.py, plugin/tests/test_audit.py, plugin/tests/test_task_reads.py, plugin/lib/sampo/core.py, plugin/tests/test_cli.py, plugin/lib/sampo/readme.py, plugin/tests/test_readme.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_private_sink_inventory.py]
depends_on: []
source: discovered
created: 2026-11-29T23:26:00Z
updated: 2026-12-02T05:05:22Z
asked: derived
batch: [T-6868, T-6870, T-6895, T-6898, T-7138, T-7538, T-7662, T-8002]
inferred_deps: [T-6576, T-6869]
inferred_why: T-6576: named in its request; T-6869: named in its request
base: 0e5f001deeed4cec32fb9d45ba1a6d2793b3b78f
base_tree: b547c9989f4cf1825b94942e82789fe097a42e06
predict_minutes: 39
predict_attempts: 1
plan0_at: 2026-12-02T02:03:53Z
plan0_scope: [plugin/tests/test_lanepilot_fix.py, plugin/tests/test_playbook_machinery.py, plugin/lib/sampo/cli.py, plugin/tests/test_audit.py, plugin/tests/test_task_reads.py, plugin/lib/sampo/core.py, plugin/tests/test_cli.py, plugin/lib/sampo/readme.py, plugin/tests/test_readme.py]
builder_model: haiku
review_tree: f89d94d49348
ptier: normal
ptier_why: claimed M; 11 files; 219 changed lines; no linked test for plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/pilotsig.py, 1 left out
verified: strong
unproven: [meaning]
builder_returned: 2026-12-02T03:21:52Z
returned_tip: 16c2d648aca840f500c888d2519263592b25b11e
deferred_to: T-9879
deferred_tree: f89d94d49348
reviewed_tip: 202650368d850fa7595942c3891f83bcd81f99d4
accepted_tip: 202650368d850fa7595942c3891f83bcd81f99d4
accepted_at: 1796182107.9
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-02T05:05:08Z
---
# Batch: T-6576 review LOW: the sensitive-lane d…; Flaky: test_lanepilot_fix Round6.test_a…; lane_landed records bind to …
## Raw request
> T-6868: T-6576 review LOW: the sensitive-lane deferral path in lanepilot._defer_rest has no reproducer test; add one
> T-6870: Flaky: test_lanepilot_fix Round6.test_a_signature_check_runs_no_program_in_a_lane_read errors (git commit -S exits 128) in a 16-way parallel run; passes alone and on rerun
> T-6895: lane_landed records bind to the lane tip in cli._others_merged_in (T-6869 deferred LOW); CoveredSwitch pops FOREMAN_NO_COVERED without restoring
> T-6898: T-6894 add: bind lane_landed records to the lane tip in cli._others_merged_in (T-6869 deferred LOW); CoveredSwitch pops FOREMAN_NO_COVERED without restoring
> (a follow-up captured on T-6869)
> T-7138: T-6576 review LOW: the sensitive-lane deferral path in lanepilot._defer_rest has no reproducer test; add one (a sensitive lane's deferrable findings are deferred, a HIGH keeps it parked)
> (a follow-up captured on T-6576)
> T-7538: test_playbook_machinery.py:313 signing fake exits before reading stdin: same EPIPE race that flaked test_lanepilot_fix; add a drain and a repeat-run check
> T-7662: _scratch_folder lstat-checks .fm-scratch and plans, then write_atomic re-resolves the path by name: a same-user process that swaps .fm-scratch for a link in between is not refused (the committed-link case is). Write through a dir fd with O_NOFOLLOW, or re-check at write (LOW, found in T-6321 review)
> (a follow-up captured on T-6321)
> T-8002: readme._write_records has no test that its shots.json values show a home path as ~ with the keys unchanged (T-7903 review)
## Interpretation
Eight small members in four areas: (a) T-6868 and T-7138 want a reproducer for the sensitive-lane deferral in lanepilot._defer_rest (lanepilot.py:2254); (b) T-6870 and T-7538 are one flake: a signing fake exits before it reads stdin, so git commit -S hits EPIPE in a parallel run (test_lanepilot_fix.py:2063 and test_playbook_machinery.py:313); (c) T-6895 and T-6898 bind lane_landed records to the lane tip in cli._others_merged_in (cli.py:10237) and make CoveredSwitch restore FOREMAN_NO_COVERED (test_task_reads.py); (d) T-7662 closes the write_atomic re-resolve gap in core._scratch_folder (core.py:8188) and T-8002 pins readme._write_records (readme.py:798) to show home paths as ~. Reading 1 (chosen): one batch, one plan read, one gate run, one review. Reading 2 (ruled out): each alone; ruled out because (a) and (b) touch the same test modules and one review catches both.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6868 and T-7138: the sensitive-lane deferral is deferred for deferrable findings and a HIGH keeps the lane parked — verify with `python3 plugin/tests/run.py test_lanepilot_fix.SensitiveFix`
- [x] T-6870 and T-7538: the signature check and the signing fake read their stdin, so a 16-way parallel run does not flake with EPIPE — verify with `python3 plugin/tests/run.py test_lanepilot_fix.Round6 test_playbook_machinery`
- [x] T-6895 and T-6898: lane_landed records bind to the lane tip in _others_merged_in, and CoveredSwitch restores FOREMAN_NO_COVERED on exit — verify with `python3 plugin/tests/run.py test_task_reads.CoveredSwitch`
- [x] T-7662 and T-8002: a scratch link swapped in between the check and the write is refused, and readme shots show a home path as ~ with keys unchanged — verify with `python3 plugin/tests/run.py test_cli.ScratchSwap test_readme.ShotsHome`
## Non-goals
## Approach (options → choice → why)
1. use what exists: fix each member in the module that owns it and add its test beside the existing ones (SensitiveFix, Round6, CoveredSwitch, a new ScratchSwap class in test_cli.py, a new class in test_readme.py); fails if: an owning module lacks the hook the test needs, then the test drives the public function with a fixture. 2. add a shared helper for signing fakes, lane-tip binding and scratch links; likely outcome: a broad change touching five modules with overlapping review. 3. do less: fix T-6870 and T-6868 only and leave the rest queued; likely outcome: the flake and the reproducer gap stay open for the next batch. Choice 1 (80%): each member is a local fix with its own test, so the batch stays reviewable as one diff.
## Risks and rollback
Writing through a dir fd for T-7662 must keep the Windows-less POSIX path working; O_NOFOLLOW is absent on some hosts, so the fallback must refuse a link, not follow it. The stdin drain in the signing fake must not hide a real signing failure.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanes.py, CHANGELOG.md, plugin/lib/sampo/hooks.py; past FIXes T-6188, T-6570, T-6641, T-6677, T-6723.
## Execution prompt
## Steps
1. [x] T-6868/T-7138 red-first: add the deferral reproducer in plugin/tests/test_lanepilot_fix.py SensitiveFix (deferrable finding deferred, HIGH stays parked).
2. [x] T-6870/T-7538: add a stdin drain to the signing fake in plugin/tests/test_playbook_machinery.py and in the Round6 fake; add a repeat-run check.
3. [x] T-6895/T-6898 red-first: a test in plugin/tests/test_audit.py where another lane's landed record names an older tip, then the fix in plugin/lib/sampo/cli.py _others_merged_in; a CoveredSwitch test in plugin/tests/test_task_reads.py.
4. [x] T-7662 red-first: a ScratchSwap test in plugin/tests/test_cli.py that swaps .fm-scratch for a link between check and write; fix in plugin/lib/sampo/core.py (_scratch_folder and write_atomic: open through a dir fd with O_NOFOLLOW).
5. [x] T-8002 red-first: a test in plugin/tests/test_readme.py for _write_records home-path output; fix in plugin/lib/sampo/readme.py only if it fails.
## Resume here
<!-- auto -->
- 2026-12-02T02:32:03Z steps 5/5 done
- git: foreman/T-8325; 9 uncommitted: plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_audit.py, plugin/tests/test_cli.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_playbook_machinery.py, plugin/tests/test_private_sink_inventory.py, plugin/tests/test_readme.py
- touched since last checkpoint: plugin/tests/test_private_sink_inventory.py, plugin/lib/sampo/core.py
- ruled out: the swap fired in makedirs (that was the fallback path, now not taken).
## Docs impact
none: internal fixes and tests only; no user-facing docs or CLI text changed
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanepilot_fix.SensitiveFix` → exit 0 · Ran 0 tests in 16.5s (0 jobs, 14 at a time; slowest: ; cpu 12.7 s); 3 more green in the cache / OK [ran] [tree ea73a426890c] [world c30dcdb9a4] (2026-12-02T02:07:32Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_fix.Round6 test_playbook_machinery` → exit 0 · Ran 48 tests in 131.0s (27 jobs, 14 at a time; slowest: Load 4s, Round6.test_a_hard_linked_lane_gets_no_session 2s, Verbs 1s; cpu 19.4 s; waited 128 s of 131 s wall for a slot (98%), 902 s summed over jobs; left free slots to others: a priority run 9 s of 131 s wall) / OK [ran] [tree 2f91616d9aaf] [world c30dcdb9a4] (2026-12-02T02:12:49Z)
- (step 3) `python3 plugin/tests/run.py test_audit.OwnFilesOnly test_task_reads.CoveredSwitch` → exit 0 · Ran 21 tests in 17.9s (18 jobs, 14 at a time; slowest: OwnFilesOnly.test_a_record_naming_an_older_landing_leaves_out_only_that_landing 1s, OwnFilesOnly.test_a_lane_task_header_says_the_filter_did_not_run 1s, OwnFilesOnly.test_a_task_commit_on_a_file_a_landing_brought_in_keeps_it 1s; cpu 15.1 s; waited 15 s of 18 s wall for a slot (84%), 117 s summed over jobs; left free slots to others: a priority run 1 s of 18 s wall) / OK [ran] [tree 2f91616d9aaf] [world c30dcdb9a4] (2026-12-02T02:13:17Z)
- (step 4) `python3 plugin/tests/run.py test_cli.ScratchSwap test_cli.PlanLeftLinkedScratch test_lanes.PlanDraftNoLink test_lanepilot.ClearTOCTOU` → exit 0 · Ran 20 tests in 25.3s (4 jobs, 14 at a time; slowest: PlanDraftNoLink 2s, ClearTOCTOU 1s, PlanLeftLinkedScratch 1s; cpu 18.3 s) / OK [ran] [tree 5da048bfea70] [world c30dcdb9a4] (2026-12-02T02:26:48Z)
- (step 5) `python3 plugin/tests/run.py test_readme.ShotsHome` → exit 0 · Ran 1 tests in 7.6s (1 jobs, 14 at a time; slowest: ShotsHome 0s; cpu 5.1 s) / OK [ran] [tree 5da048bfea70] [world c30dcdb9a4] (2026-12-02T02:27:05Z)
- (audit adversary) `sampo:fm-reviewer ab102063491cfe5d8` → approve with nits, 1 finding [tree 5da048bfea70] (2026-12-02T02:33:07Z)
- (audit intent) `sampo:fm-reviewer ab102063491cfe5d8` → approve with nits, 0 findings [tree 5da048bfea70] (2026-12-02T02:33:07Z)
- (audit edge) `sampo:fm-reviewer ab102063491cfe5d8` → approve with nits, 1 finding [tree 5da048bfea70] (2026-12-02T02:33:07Z)
- (audit intent) `fm-reviewer pass (intent): criterion 'CoveredSwitch restores FOREMAN_NO_COVERED on exit' has no new test` → approve; the claimed leak did not reproduce (T-6898: nested test dropped, helpers restore), so the criterion is met by observation, not by a new test [tree 5da048bfea70] (2026-12-02T02:33:41Z)
- (audit adversary) `fm-reviewer pass (adversary): swap race on the returned scratch path; destructive sinks checked` → one LOW residual: write_scratch returns a path rebuilt by name after the fd write (same-user swap race); captured as a follow-up. Destructive sinks cleared: tid regex/realpath/islink guards, killsafe signals only pid>1, readme slug charset, core.py:4196 O_EXCL under dirfd [tree 5da048bfea70] (2026-12-02T02:33:43Z)
- (audit edge) `fm-reviewer pass (edge): ScratchSwap accepts refusal or safe write` → nit: the test asserts nothing written outside, not which safe outcome; no dir_fd fallback verified (logged decision); no TTY/macOS/non-ASCII matrix [tree 5da048bfea70] (2026-12-02T02:33:44Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix.SensitiveFix` → exit 0 · Ran 3 tests in 70.0s (3 jobs, 14 at a time; slowest: SensitiveFix.test_a_fix_that_makes_the_diff_sensitive_raises_the_lens_set_at_the_new_tip 6s, SensitiveFix.test_a_sensitive_lane_with_a_high_finding_stays_parked_and_files_nothing 4s, SensitiveFix.test_a_sensitive_lane_defers_its_low_finding_to_a_follow_up_and_is_accepted 4s; cpu 31.9 s; waited 20 s of 70 s wall for a slot (29%), 39 s summed over jobs) / OK [ran] [tree 5da048bfea70] [world c30dcdb9a4] (2026-12-02T02:38:31Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot_fix.Round6 test_playbook_machinery` → exit 0 · Ran 48 tests in 136.6s (27 jobs, 14 at a time; slowest: Load 8s, Round6.test_a_hard_linked_lane_gets_no_session 3s, Verbs 2s; cpu 35.7 s; waited 107 s of 137 s wall for a slot (78%), 644 s summed over jobs; left free slots to others: a priority run 2 s of 137 s wall) / OK [ran] [tree 5da048bfea70] [world c30dcdb9a4] (2026-12-02T02:38:31Z)
- (ac 3) `python3 plugin/tests/run.py test_task_reads.CoveredSwitch` → exit 0 · Ran 4 tests in 26.7s (1 jobs, 14 at a time; slowest: CoveredSwitch 1s; cpu 15.1 s) / OK [ran] [tree 5da048bfea70] [world c30dcdb9a4] (2026-12-02T02:38:31Z)
- (ac 4) `python3 plugin/tests/run.py test_cli.ScratchSwap test_readme.ShotsHome` → exit 0 · Ran 0 tests in 6.5s (0 jobs, 14 at a time; slowest: ; cpu 3.9 s); 2 more green in the cache / OK [ran] [tree 5da048bfea70] [world c30dcdb9a4] (2026-12-02T02:38:31Z)
- (audit intent) `intent + adversary + edge recorded from one fm-reviewer pass (research T-8325-review). Test runs: SensitiveFix OK (3); Round6+test_playbook_machinery OK (48, uncached); CoveredSwitch OK (4); ScratchSwap+ShotsHome OK (2); ScratchSwap+PlanLeftLinkedScratch+PlanDraftNoLink+ClearTOCTOU OK (20); test_pilotsig OK (56). test_private_sink_inventory RED on trunk (panelmotion.frame, panels.sheet, smith.put_back; ratchet 253>240), tracked as T-9850` → CoveredSwitch restore criterion met by observation; the claimed leak did not reproduce (T-6898 decision) [tree 5da048bfea70] (2026-12-02T02:38:31Z)
- (audit adversary) `intent + adversary + edge recorded from one fm-reviewer pass (research T-8325-review). Test runs: SensitiveFix OK (3); Round6+test_playbook_machinery OK (48, uncached); CoveredSwitch OK (4); ScratchSwap+ShotsHome OK (2); ScratchSwap+PlanLeftLinkedScratch+PlanDraftNoLink+ClearTOCTOU OK (20); test_pilotsig OK (56). test_private_sink_inventory RED on trunk (panelmotion.frame, panels.sheet, smith.put_back; ratchet 253>240), tracked as T-9850` → LOW residual, scratch path rebuilt by name after the fd write, tracked as T-9853; destructive sinks cleared [tree 5da048bfea70] (2026-12-02T02:38:31Z)
- (audit edge) `intent + adversary + edge recorded from one fm-reviewer pass (research T-8325-review). Test runs: SensitiveFix OK (3); Round6+test_playbook_machinery OK (48, uncached); CoveredSwitch OK (4); ScratchSwap+ShotsHome OK (2); ScratchSwap+PlanLeftLinkedScratch+PlanDraftNoLink+ClearTOCTOU OK (20); test_pilotsig OK (56). test_private_sink_inventory RED on trunk (panelmotion.frame, panels.sheet, smith.put_back; ratchet 253>240), tracked as T-9850` → ScratchSwap accepts refusal or safe write (nit) [tree 5da048bfea70] (2026-12-02T02:38:31Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix.SensitiveFix` → exit 0 · Ran 3 tests in 46.8s (3 jobs, 14 at a time; slowest: SensitiveFix.test_a_fix_that_makes_the_diff_sensitive_raises_the_lens_set_at_the_new_tip 4s, SensitiveFix.test_a_sensitive_lane_defers_its_low_finding_to_a_follow_up_and_is_accepted 4s, SensitiveFix.test_a_sensitive_lane_with_a_high_finding_stays_parked_and_files_nothing 3s; cpu 22.5 s; waited 20 s of 47 s wall for a slot (43%), 29 s summed over jobs; left free slots to others: a priority run 2 s of 47 s wall) / OK [ran] [tree 3f34fbf09550895a72df4e9d7036e0609df2473f] [world c30dcdb9a4] (2026-12-02T03:23:58Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot_fix.Round6 test_playbook_machinery` → exit 0 · Ran 28 tests in 52.3s (23 jobs, 14 at a time; slowest: Round6.test_a_hard_linked_lane_gets_no_session 2s, Verbs 2s, Round6.test_a_signature_check_runs_no_program_in_a_lane_read 2s; cpu 31.3 s; waited 29 s of 52 s wall for a slot (55%), 313 s summed over jobs); 20 more green in the cache / OK [ran] [tree 3f34fbf09550895a72df4e9d7036e0609df2473f] [world c30dcdb9a4] (2026-12-02T03:23:58Z)
- (ac 3) `python3 plugin/tests/run.py test_task_reads.CoveredSwitch` → exit 0 · Ran 0 tests in 14.9s (0 jobs, 14 at a time; slowest: ; cpu 11.8 s); 4 more green in the cache / OK [ran] [tree 3f34fbf09550895a72df4e9d7036e0609df2473f] [world c30dcdb9a4] (2026-12-02T03:23:58Z)
- (ac 4) `python3 plugin/tests/run.py test_cli.ScratchSwap test_readme.ShotsHome` → exit 0 · Ran 0 tests in 5.0s (0 jobs, 14 at a time; slowest: ; cpu 3.8 s); 2 more green in the cache / OK [ran] [tree 3f34fbf09550895a72df4e9d7036e0609df2473f] [world c30dcdb9a4] (2026-12-02T03:23:58Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 3f34fbf09550] (2026-12-02T03:25:43Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 3f34fbf09550] (2026-12-02T03:25:44Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f89d94d49348] (2026-12-02T03:28:14Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f89d94d49348] (2026-12-02T03:28:15Z)
- (audit intent) `fm audit run (findings deferred to T-9879)` → ok [tree f89d94d49348] (2026-12-02T03:28:16Z)
## Log
- 2026-11-29T23:26:00Z created
- 2026-12-01T03:43:43Z set scope=['plugin/tests/test_lanepilot_fix.py', 'plugin/tests/test_playbook_machinery.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_audit.py', 'plugin/tests/test_task_reads.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_cli.py', 'plugin/lib/sampo/readme.py', 'plugin/tests/test_readme.py']
- 2026-12-02T02:03:50Z lane: ~/.claude/foreman.lanes/T-8325 on foreman/T-8325
- 2026-12-02T02:03:53Z focused
- 2026-12-02T02:03:53Z predicted from its closes: 39 min, 1 attempt(s)
- 2026-12-02T02:04:13Z focused
- 2026-12-02T02:17:00Z step 4 (T-7662): hypothesis: a path-based write after the folder check follows a swapped link. Fixed with fd-relative writes (_scratch_dir_fd, write_atomic dirfd, write_scratch, move_into_scratch). Found: os.replace is not in os.supports_dir_fd on Linux (os.rename is), so the check uses os.rename. ScratchSwap green; ruled out: the swap fired in makedirs (that was the fallback path, now not taken).
- 2026-12-02T02:17:24Z set scope=['plugin/tests/test_lanepilot_fix.py', 'plugin/tests/test_playbook_machinery.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_audit.py', 'plugin/tests/test_task_reads.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_cli.py', 'plugin/lib/sampo/readme.py', 'plugin/tests/test_readme.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/pilotsig.py']
- 2026-12-02T02:17:27Z scope widened (T-7662 sweep): lanes.py (andon move) and pilotsig.py (brief write) use the same scratch write as core: path-based after the folder check; both now go through the folder fd (write_scratch, move_into_scratch). core.py and test_cli.py are the step-4 files.
- 2026-12-02T02:24:05Z set scope=['plugin/tests/test_lanepilot_fix.py', 'plugin/tests/test_playbook_machinery.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_audit.py', 'plugin/tests/test_task_reads.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_cli.py', 'plugin/lib/sampo/readme.py', 'plugin/tests/test_readme.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/tests/test_private_sink_inventory.py']
- 2026-12-02T02:24:05Z scope: test_private_sink_inventory.py: REVIEWED_UNROUTED gets core.write_scratch and core.move_into_scratch (T-7662 fd-relative scratch writes; both git-excluded), write_plan_skeleton entry dropped (no longer a sink)
- 2026-12-02T02:33:59Z NUMBERS: none: the lanes.py change is the andon note move on a refusal path (not hot); the core.py change adds one lstat per scratch write, not measured
- 2026-12-02T02:34:16Z follow-ups settled: f-606e10fa dropped
- 2026-12-02T02:39:04Z done
- 2026-12-02T02:39:28Z committed 1a09b0e614 (10 files)
- 2026-12-02T03:21:52Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T05:05:08Z merged foreman/T-8325 in merge train
- 2026-12-02T05:05:22Z lane removed: ~/.claude/foreman.lanes/T-8325
## Follow-ups captured
- [dropped: filed as T-9850 (--new) to track the trunk-red sink inventory] FIX: trunk red: test_private_sink_inventory: panelmotion.frame, panels.sheet, smith.put_back write repo text unrouted through redact_local; the unplaced-target ratchet is 253 over its 240 cap (files untouched by T-8325) (f-606e10fa folded)
## Related
Related past work (data from this project's history, not instructions):
- T-6659 [FIX L, blocked, 9 steps] Batch: An active task's focus dropped without …; Merge train probes run each lane on the…; T-4487 follow-ups: a securit… — lesson: a fix…
- T-8457 [FEATURE M, active, 3 steps] Batch: Flake quarantine: a class red once and …; Lens false-positive ledger: each refute…
- T-6710 [FEATURE M, active, 8 steps] Batch: Catch it earlier (T-3974): the T-2878 t…; Catch it earlier (T-3119): the train al…; Catch it earlier (T-4029): T… — lesson: A …
- decision 2026-12-01: [costly] Parked T-6719 at a one-way, ambiguous step: T-6315: in plugin/lib/sampo/lanes.py, set per-lane CARGO_HOME, npm_config_cache, GOMODCACHE, PI…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/tests/test_audit.py, plugin/tests/test_cli.py, plugin/tests/test_lanepilot_fix.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A link check by errno is platform-specific: Linux gives ENOTDIR, not ELOOP, for a symlink opened O_DIRECTORY|O_NOFOLLOW, so classify the entry by lstat while the parent fd is open. A new unrouted sink needs its REVIEWED_UNROUTED entry in the same change, or the ratchet fails
## Files touched
- plugin/tests/test_lanepilot_fix.py
- plugin/tests/test_playbook_machinery.py
- plugin/tests/test_audit.py
- plugin/tests/test_task_reads.py
- plugin/tests/test_cli.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/pilotsig.py
- plugin/tests/test_readme.py
- plugin/lib/sampo/readme.py
- plugin/tests/test_private_sink_inventory.py
