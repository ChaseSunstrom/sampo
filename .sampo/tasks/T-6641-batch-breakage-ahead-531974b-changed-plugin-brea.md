---
id: T-6641
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/ahead.py, plugin/tests/test_ahead.py, plugin/tests/test_breakage_probe.py]
depends_on: []
source: foresight
created: 2026-11-26T01:49:57Z
updated: 2026-11-28T01:29:01Z
asked: derived
batch: [T-3368, T-4043, T-6207, T-6279]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_ahead.py -q, python3 -m pytest plugin/tests/test_breakage_probe.py -q]
base: b7f27931860d83c73eaf0a2f2774cfeadea890d9
base_tree: 77b602d396a55ec2703cba0ffad1b32457014741
predict_minutes: 25
predict_attempts: 1
plan0_at: 2026-11-28T00:06:41Z
plan0_scope: [plugin/lib/sampo/ahead.py, plugin/tests/test_ahead.py, plugin/tests/test_breakage_probe.py]
base_note: Calibration: this plan states Choice 60% where FIX M closes (366) held on the first finish 89% of the time: 29 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_model: haiku
review_tree: 89393e335fee
ptier: trivial
ptier_why: tests only
verified: strong
unproven: [meaning]
builder_returned: 2026-11-28T01:02:43Z
returned_tip: e962f8dad132da093772e57ce2ef743f2d2e3dfd
deferred_to: T-7541
deferred_tree: 89393e335fee
reviewed_tip: 19acd2f668712e39732ea42e93cb7620cc012b3a
accepted_tip: 19acd2f668712e39732ea42e93cb7620cc012b3a
accepted_at: 1795827974.3
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-28T01:21:48Z
---
# Batch: Breakage ahead: 531974b changed plugin/…; Breakage ahead: be77832 changed plugin/…; Breakage ahead: ecc2312 chan…
## Raw request
> T-3368: Breakage ahead: 531974b changed plugin/lib/sampo/night.py without plugin/lib/sampo/cli.py, which changed with it in most past commits
> foresight-cochange plugin/lib/sampo/cli.py
> (Filed at low priority: trigger foresight-cochange has precision 0.20 over its last 5 closed captures; fm triggers shows the record.)
> T-4043: Breakage ahead: be77832 changed plugin/tests/test_guard.py without plugin/lib/fmguard.py, which changed with it in most past commits
> foresight-cochange plugin/lib/fmguard.py
> (Filed at low priority: trigger foresight-cochange has precision 0.20 over its last 5 closed captures; fm triggers shows the record.)
> T-6207: Breakage ahead: ecc2312 changed plugin/tests/test_lanepilot.py without plugin/lib/sampo/lanepilot.py, which changed with it in most past commits
> foresight-cochange plugin/lib/sampo/lanepilot.py
> Probe: plugin/lib/sampo/lanepilot.py refers to check, changed in plugin/tests/test_lanepilot.py
> (Filed at low priority: trigger foresight-cochange has precision 0.20 over its last 5 closed captures; fm triggers shows the record.)
> T-6279: Breakage ahead: 6e5af5f changed plugin/tests/test_lanepilot_fix.py without docs/map/ops-1.md, which changed with it in most past commits
> foresight-cochange docs/map/ops-1.md
> Probe: docs/map/ops-1.md refers to argv, changed in plugin/tests/test_lanepilot_fix.py
> (Filed at low priority: trigger foresight-cochange has precision 0.20 over its last 5 closed captures; fm triggers shows the record.)
## Interpretation
Reading 1: do T-3368, T-4043, T-6207, T-6279 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6641. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3368: Breakage ahead: 531974b changed plugin/lib/sampo/night.py without… works — verify with `python3 plugin/tests/run.py test_night test_cli`
- [x] T-4043: Breakage ahead: be77832 changed plugin/tests/test_guard.py without… works — verify with `python3 plugin/tests/run.py test_guard`
- [x] T-6207: Breakage ahead: ecc2312 changed plugin/tests/test_lanepilot.py without… works — verify with `python3 plugin/tests/run.py test_lanepilot`
- [x] T-6279: Breakage ahead: 6e5af5f changed plugin/tests/test_lanepilot_fix.py without… works — verify with `python3 plugin/tests/run.py test_lanepilot_fix && grep -q 'argv' docs/map/ops-1.md`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: the co-change evidence names the partner file in each brief, so add a failing test per pair that asserts the partner changed in the same commit, then update the partner files. Fails if: the partner edit is not actually needed and the test is wrong. 2. Do less: file the four co-change notes as low priority and change nothing, as the filed notes already do. Likely outcome: the batch closes without fixing any breakage. 3. Write failing tests for all four pairs first, then make each pair consistent by reading the partner code and changing it only where the test shows a real gap. Fails if: a partner change breaks its own module tests, which the close-time run would catch. Choice 3 (60%): the trigger precision is only 0.20, so the evidence is weak. Reading each pair before editing separates real breakage from noise.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/lib/sampo/concerns.py, plugin/lib/sampo/core.py, plugin/tests/test_concerns_seen.py.
## Execution prompt
## Steps
1. [x] T-3368: Breakage ahead: 531974b changed plugin/lib/sampo/night.py without…
2. [x] T-4043: Breakage ahead: be77832 changed plugin/tests/test_guard.py without…
3. [x] T-6207: Breakage ahead: ecc2312 changed plugin/tests/test_lanepilot.py without…
4. [x] T-6279: Breakage ahead: 6e5af5f changed plugin/tests/test_lanepilot_fix.py without…
## Resume here
## Docs impact
none: test-only change, no docs affected
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_guard` → exit 0 · Ran 19 tests in 85.8s (10 jobs, 16 at a time; slowest: Hook 4s, Collect 1s, RuleIds 1s; cpu 32.7 s; waited 52 s of 86 s wall for a slot (61%), 210 s summed over jobs); 848 more green in the cache / OK [ran] [tree cfcc001fd95a] [world c30dcdb9a4] (2026-11-28T00:12:43Z)
- (step 1) `python3 plugin/tests/run.py test_night test_cli` → exit 0 · Ran 21 tests in 92.2s (19 jobs, 16 at a time; slowest: Journey 3s, Sample 2s, GenesisStep 1s; cpu 34.5 s; waited 60 s of 92 s wall for a slot (65%), 339 s summed over jobs); 290 more green in the cache / OK [ran] [tree cfcc001fd95a] [world c30dcdb9a4] (2026-11-28T00:12:50Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot` → ✗ exit 1 · Ran 359 tests in 656.8s (286 jobs, 16 at a time; slowest: LastLineReaders.test_every_last_line_reader_is_named_with_its_proof 6s, DriverNames 5s, Exhausted 5s; cpu 409.3 s; waited 634 s of 657 s wall for a slot (96%), 9262 s summed over jobs; left free slots to others: a priority run 99 s of 657 s wall); 129 more green in the cache / FAILED (1 classes: test_lanepilot_fix.Round6.test_a_signature_check_runs_no_program_in_a_lane_read) [ran] [tree cfcc001fd95a] [world c30dcdb9a4] (2026-11-28T00:30:21Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 346 tests in 224.0s (268 jobs, 16 at a time; slowest: ScratchRepoNotPlanted 8s, SpendCap 6s, LoopExits 5s; cpu 390.6 s; waited 200 s of 224 s wall for a slot (89%), 2610 s summed over jobs; left free slots to others: a priority run 22 s of 224 s wall); 142 more green in the cache / OK [ran] [tree 681c5e40a40a] [world c30dcdb9a4] (2026-11-28T00:36:44Z)
- (step 4) `python3 plugin/tests/run.py test_lanepilot_fix && grep -q 'argv' docs/map/ops-1.md` → exit 0 · Ran 0 tests in 16.2s (0 jobs, 16 at a time; slowest: ; cpu 13.8 s); 155 more green in the cache / OK [ran] [tree 681c5e40a40a] [world c30dcdb9a4] (2026-11-28T00:37:06Z)
- (audit intent) `fm-reviewer intent lens, saved as T-6641-review; answered each finding` → Changes needed; answered: per-pair decisions logged (no edits needed), T-6279 grep recorded as weak, stdin drain justified as criterion-4 fix, test_playbook_machinery captured as T-7538 [tree 681c5e40a40a] (2026-11-28T00:39:47Z)
- (audit adversary) `fm-reviewer adversary lens over the diff` → Clean: the only hunk is a test-only stub drain; destructive sinks it checked (os.remove, _kill_group) are unchanged [tree 681c5e40a40a] (2026-11-28T00:39:48Z)
- (ac 1) `python3 plugin/tests/run.py test_night test_cli` → exit 0 · Ran 215 tests in 59.5s (103 jobs, 16 at a time; slowest: TaskLifecycle 18s, CaptureAndIntake 7s, Night.test_a_night_runs_its_jobs_and_the_digest_says_so 5s; cpu 131.3 s; waited 15 s of 59 s wall for a slot (26%), 118 s summed over jobs); 96 more green in the cache / OK [ran] [tree 681c5e40a40a] [world c30dcdb9a4] (2026-11-28T00:44:05Z)
- (ac 2) `python3 plugin/tests/run.py test_guard` → exit 0 · Ran 837 tests in 188.6s (249 jobs, 16 at a time; slowest: ScriptReadSpeed 26s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 19s, SameAsFm 14s; cpu 352.9 s; waited 156 s of 189 s wall for a slot (83%), 1996 s summed over jobs; left free slots to others: a priority run 30 s of 189 s wall); 30 more green in the cache / OK [ran] [tree 681c5e40a40a] [world c30dcdb9a4] (2026-11-28T00:44:05Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T00:36:44Z [ran] [tree 681c5e40a40a] [world c30dcdb9a4] (2026-11-28T00:44:05Z)
- (ac 4) `python3 plugin/tests/run.py test_lanepilot_fix && grep -q 'argv' docs/map/ops-1.md` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T00:37:06Z [ran] [tree 681c5e40a40a] [world c30dcdb9a4] (2026-11-28T00:44:05Z)
- (audit edge) `intent + adversary (fm-reviewer, saved as T-6641-review); four criteria by evidence (night+cli, guard, lanepilot, lanepilot_fix+grep); flaky stub fixed` → stub drains stdin; 0/300 repro failures vs 78-91/300 before [tree 681c5e40a40a] (2026-11-28T00:44:05Z)
- (audit self) `intent + adversary (fm-reviewer, saved as T-6641-review); four criteria by evidence (night+cli, guard, lanepilot, lanepilot_fix+grep); flaky stub fixed` → no findings [tree 681c5e40a40a] (2026-11-28T00:44:05Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 2f58e58eda4b] (2026-11-28T01:04:14Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2f58e58eda4b] (2026-11-28T01:04:14Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 89393e335fee] (2026-11-28T01:06:11Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 89393e335fee] (2026-11-28T01:06:11Z)
- (audit intent) `fm audit run (findings deferred to T-7541)` → ok [tree 89393e335fee] (2026-11-28T01:06:11Z)
## Log
- 2026-11-26T01:49:57Z created
- 2026-11-27T14:04:04Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:04:28Z planning pass: scope plugin/lib/sampo/ahead.py, plugin/tests/test_ahead.py, plugin/tests/test_breakage_probe.py
- 2026-11-28T00:06:39Z lane: ~/.claude/foreman.lanes/T-6641 on foreman/T-6641
- 2026-11-28T00:06:41Z focused
- 2026-11-28T00:06:41Z predicted from its closes: 25 min, 1 attempt(s)
- 2026-11-28T00:32:58Z scope: plugin/tests/test_lanepilot_fix.py is criterion 4's own file. Its signing stub did not drain stdin, so git's commit payload write raced the stub's exit (gpg failed to sign the data; 78-91 of 300 in a standalone repro, 0 of 300 with the drain; 1 of 4 isolated test runs red before, 8 of 8 green after). The stub now runs cat >/dev/null first.
- 2026-11-28T00:39:27Z decision: T-3368 no edit. cli.py names none of the night.py defs that 531974b changed (only cmd_night via a lazy string, unchanged); test_night and test_cli green.
- 2026-11-28T00:39:27Z decision: T-4043 no edit. be77832's test_guard.py change is test-only; fmguard.py never names test symbols; test_guard green.
- 2026-11-28T00:39:28Z decision: T-6207 no edit. ecc2312's code lives in core.py and pilotsig.py; the new RepeatedException test covers it; lanepilot.py needs no change; test_lanepilot green.
- 2026-11-28T00:39:28Z decision: T-6279 test-side fix only (the stdin drain in test_lanepilot_fix.py). The grep criterion matches pre-existing text, so it proves nothing; left as is and noted.
- 2026-11-28T00:44:36Z done
- 2026-11-28T00:44:45Z committed e962f8dad (2 files)
- 2026-11-28T01:02:43Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T01:21:48Z merged foreman/T-6641 in merge train
- 2026-11-28T01:29:01Z lane removed: ~/.claude/foreman.lanes/T-6641
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6797 [CLEAN M, active, 2 steps] Batch: Wrapper sets outside the guard drift fr…; fastbuild.corpus and test_fast_equiv ke… — lesson: a flag after any wrapper hides the …
- T-6654 [FIX M, done, 4 steps] Batch: Work on CHANGELOG.md, plugin/lib/sampo/…; Work on CHANGELOG.md, plugin/lib/sampo/…; gap: plugin/lib/sampo/shade.…
- T-6855 [FEATURE M, blocked, 2 steps] Batch: Custom art engine for cards: procedural…; SVG panel variety: every panel kind get… — lesson: A flag that a sibling mode silen…
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- the similar finished task took 4 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_ahead.py
## Why not caught
none: the repeated signature-test run would catch a regression of the drain
## Lessons
- A fake program that exits before reading its stdin races the writer: git gets EPIPE and reports a gpg failure only sometimes; drain stdin in every stub
## Plan gaps
- failed first: step 3 T-6207: Breakage ahead: ecc2312 changed plugin/tests/test_lanepilot.py without…
## Files touched
- plugin/tests/test_lanepilot_fix.py
