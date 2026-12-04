---
id: T-6825
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/core.py, plugin/tests/test_plan_gate.py, plugin/tests/test_core.py, plugin/tests/test_plan_gate_reads.py]
depends_on: []
source: user
created: 2026-11-26T01:51:38Z
updated: 2026-11-28T16:50:56Z
asked: derived
batch: [T-5798, T-6209]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_plan_gate.py plugin/tests/test_core.py -q, python3 -m pytest plugin/tests/test_plan_multiline_verify.py -q, python3 -m pytest plugin/tests/test_plan_gate_reads.py -q]
base: cda1e9f20094a4b20704dcd7bf5df41ee72121c8
base_tree: 09646e13d205b0ae7e0f77358b736232c411defe
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-28T14:51:54Z
plan0_scope: [plugin/lib/sampo/core.py, plugin/tests/test_plan_gate.py, plugin/tests/test_core.py]
builder_model: haiku
review_tree: 776ceebfe405
changes_asked: a58a9b08ff3e835d8
changes_asked_at: 2026-11-28T14:57:27Z
changes_asked_tree: 808bd6cebd2b
ptier: normal
ptier_why: claimed M; no linked test for plugin/lib/sampo/core.py
verified: strong
builder_returned: 2026-11-28T15:01:16Z
returned_tip: 00a3c6990c4f68985288d8b43be7e0f234e0c512
pilot_for: 2026-11-28T15:01:16Z
reviewed_tip: 00a3c6990c4f68985288d8b43be7e0f234e0c512
accepted_tip: 00a3c6990c4f68985288d8b43be7e0f234e0c512
accepted_at: 1795883635.1
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-28T15:01:16Z
pilot_done_tip: 00a3c6990c4f68985288d8b43be7e0f234e0c512
pilot_done_at: 2026-11-28T16:33:56Z
lane_stop: merged 2026-11-28T16:50:54Z
---
# Batch: Plan gate miscounts options: core._NUM_…; core._NUM_RE eats the separator the nex…
## Raw request
> T-5798: Plan gate miscounts options: core._NUM_RE's trailing [ \t]* eats the space the next marker needs, so 'at load 35. 2) do less' reads '35.' as a marker and misses '2)'
> T-6209: core._NUM_RE eats the separator the next option marker needs: 'at load 35. 2) do less' reads as a marker '35.' that swallows the space, so '2)' is missed and the plan gate says 'Approach names 1 option' for a plan with three (T-5789's plan, night 2026-11-22). Make the trailing [ \t]* a lookahead (or require the delimiter to be followed by a space for '.'), test with a decimal or a sentence-ending number right before the next marker
## Interpretation
Reading 1: do T-5798, T-6209 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6825. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-5798: an Approach with a decimal or a sentence-ending number right before the next option marker counts all its options — verify with `python3 plugin/tests/run.py test_plan_gate_reads -k number_before_marker`
- [x] T-6209: core._NUM_RE eats the separator the next option marker needs: 'at load 35. 2) do less'… works — verify with `python3 plugin/tests/run.py test_plan_gate_reads -k NUM_RE`
## Non-goals
## Approach (options → choice → why)
1) use what exists: change the trailing [ \t]* in core._NUM_RE to a lookahead so the space stays for the next marker; fails if: a marker written with no space before its text stops matching. 2) do less: require a space only after a period delimiter; likely outcome: '35. 2) do less' still reads 35. as a marker, so the bug stays. 3) rewrite the marker scan to accept only 1), 2), 3) in order; likely outcome: correct, but a larger change than the fault needs. Choice 1 (85%): the one-line lookahead removes the consumed separator, and a test using T-5789's real text pins it.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_evidence_quality.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/tests/test_hooks.py, plugin/lib/sampo/cli.py; past FIXes T-6698, T-6756, T-6950, T-7195, T-7358.
## Execution prompt
## Steps
1. [x] T-5798: test-first with T-5789's real text ('… 57 s wall at load 35. 2) do less: …' and '3.4 s CPU'), then make the marker's trailing whitespace a lookahead so it consumes nothing the next marker needs
2. [x] T-6209: core._NUM_RE eats the separator the next option marker needs: 'at load 35. 2) do less'…
## Resume here
## Docs impact
none: an internal marker regex; no user doc describes how options are counted
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_plan_gate_reads -k number_before_marker 2>&1 | tail -40` → ✗ exit 1 · FAILED (1 classes: test_plan_gate_reads.NumberBeforeMarker) / ✗ exit 1 (6.1 s; last 15 of 15 lines) [ran] [tree f28fe947ff9f] [world c30dcdb9a4] (2026-11-28T14:52:40Z)
- (ac 1) `python3 plugin/tests/run.py test_plan_gate_reads -k number_before_marker 2>&1 | head -30` → ✗ exit 1 · FAILED (1 classes: test_plan_gate_reads.NumberBeforeMarker) / ✗ exit 1 (1.8 s; last 15 of 15 lines) [ran] [tree fbb08ebaa2e9] [world c30dcdb9a4] (2026-11-28T14:52:54Z)
- (ac 2) `python3 plugin/tests/run.py test_plan_gate_reads -k NUM_RE 2>&1 | head -25` → ✗ exit 1 · FAILED (1 classes: test_plan_gate_reads.NumberBeforeMarker) / ✗ exit 1 (1.6 s; last 23 of 23 lines) [ran] [tree 01c69592031a] [world c30dcdb9a4] (2026-11-28T14:53:06Z)
- (step 1) `python3 plugin/tests/run.py test_plan_gate_reads -k number_before_marker` → exit 0 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: NumberBeforeMarker 0s; cpu 0.9 s) / OK [ran] [tree 808bd6cebd2b] [world c30dcdb9a4] (2026-11-28T14:53:26Z)
- (step 2) `python3 plugin/tests/run.py test_plan_gate_reads -k NUM_RE` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: NumberBeforeMarker 0s; cpu 1.0 s) / OK [ran] [tree 808bd6cebd2b] [world c30dcdb9a4] (2026-11-28T14:53:31Z)
- `python3 plugin/tests/run.py test_plan_gate_reads -k number_before_marker` → ✗ exit 1 · Ran 1 tests in 5.1s (1 jobs, 16 at a time; slowest: NumberBeforeMarker 0s; cpu 4.9 s) / FAILED (1 classes: test_plan_gate_reads.NumberBeforeMarker) (start tree + this task's tests) [ran] [tree 808bd6cebd2b] [world c30dcdb9a4] (2026-11-28T14:54:20Z)
- `python3 plugin/tests/run.py test_plan_gate_reads -k number_before_marker` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: NumberBeforeMarker 0s; cpu 1.1 s) / OK [ran] [tree 808bd6cebd2b] [world c30dcdb9a4] (2026-11-28T14:54:20Z)
- (step 2) `python3 plugin/tests/run.py test_plan_gate_reads -k NUM_RE` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: NumberBeforeMarker 0s; cpu 1.1 s) / OK [ran] [tree 7b75a3cfa4b3] [world c30dcdb9a4] (2026-11-28T14:59:10Z)
- (ac 1) `python3 plugin/tests/run.py test_plan_gate_reads -k number_before_marker` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: NumberBeforeMarker 0s; cpu 1.0 s) / OK [ran] [tree 7b75a3cfa4b3] [world c30dcdb9a4] (2026-11-28T14:59:24Z)
- (ac 2) `python3 plugin/tests/run.py test_plan_gate_reads -k NUM_RE` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T14:59:10Z [ran] [tree 7b75a3cfa4b3] [world c30dcdb9a4] (2026-11-28T14:59:24Z)
- (audit intent) `fm-reviewer pass (intent, adversary, edge) on the diff; its intent and edge findings fixed in-lane and re-run` → changes needed (_LET_RE same separator bug) - fixed, test_LET_RE_keeps_the_space_after_a_letter_full_stop [tree 7b75a3cfa4b3] (2026-11-28T14:59:24Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge) on the diff; its intent and edge findings fixed in-lane and re-run` → changes needed (option parts padded; empty last option before Choice) - fixed, test_a_long_run_of_spaces_before_a_choice_still_cuts_the_last_option [tree 7b75a3cfa4b3] (2026-11-28T14:59:24Z)
- (audit adversary) `fm-reviewer pass (intent, adversary, edge) on the diff; its intent and edge findings fixed in-lane and re-run` → ok (a match can only be added, never removed; no sink) [tree 7b75a3cfa4b3] (2026-11-28T14:59:24Z)
- (audit intent) `fm-reviewer pass (intent, adversary, edge) on the diff; its intent and edge findings fixed in-lane and re-run` → changes needed (_LET_RE same separator bug) - fixed, test_LET_RE_keeps_the_space_after_a_letter_full_stop [tree 7b75a3cfa4b3] (2026-11-28T14:59:43Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge) on the diff; its intent and edge findings fixed in-lane and re-run` → changes needed (option parts padded; empty last option before Choice) - fixed, test_a_long_run_of_spaces_before_a_choice_still_cuts_the_last_option [tree 7b75a3cfa4b3] (2026-11-28T14:59:43Z)
- (audit adversary) `fm-reviewer pass (intent, adversary, edge) on the diff; its intent and edge findings fixed in-lane and re-run` → ok (a match can only be added, never removed; no sink) [tree 7b75a3cfa4b3] (2026-11-28T14:59:43Z)
- (ac 1) `python3 plugin/tests/run.py test_plan_gate_reads -k number_before_marker` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: NumberBeforeMarker 0s; cpu 1.2 s) / OK [ran] [tree 776ceebfe40503f1cae3cde430f5c70bce743c16] [world c30dcdb9a4] (2026-11-28T15:01:21Z)
- (ac 2) `python3 plugin/tests/run.py test_plan_gate_reads -k NUM_RE` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: NumberBeforeMarker 0s; cpu 1.1 s) / OK [ran] [tree 776ceebfe40503f1cae3cde430f5c70bce743c16] [world c30dcdb9a4] (2026-11-28T15:01:21Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 776ceebfe405] (2026-11-28T16:33:49Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 776ceebfe405] (2026-11-28T16:33:50Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 776ceebfe405] (2026-11-28T16:33:50Z)
## Log
- 2026-11-26T01:51:38Z created
- 2026-11-27T14:11:36Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:12:33Z planning pass: scope plugin/lib/sampo/core.py, plugin/tests/test_plan_gate.py, plugin/tests/test_core.py
- 2026-11-28T14:51:52Z lane: ~/.claude/foreman.lanes/T-6825 on foreman/T-6825
- 2026-11-28T14:51:54Z focused
- 2026-11-28T14:51:54Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-28T14:52:04Z focused
- 2026-11-28T14:53:12Z scope widened: plugin/tests/test_plan_gate_reads.py holds the criteria's verify tests (test_plan_gate_reads -k ...), so its tests go there
- 2026-11-28T14:53:21Z set scope=['plugin/lib/sampo/core.py', 'plugin/tests/test_plan_gate.py', 'plugin/tests/test_core.py', 'plugin/tests/test_plan_gate_reads.py']
- 2026-11-28T14:54:31Z step 1+2: _NUM_RE trailing [ \t]* became a lookahead (T-5798, T-6209 one fix); tests NumberBeforeMarker in test_plan_gate_reads
- 2026-11-28T14:59:50Z affected tests waived: lane worker: the affected set (296 of 755 files) is run by the train's full gate when the lane lands; ran the plan-gate suites here (364 tests OK) and the step tests
- 2026-11-28T14:59:53Z done
- 2026-11-28T15:00:00Z committed 66468f2273 (3 files)
- 2026-11-28T15:01:16Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T16:50:54Z merged foreman/T-6825 in merge train
- 2026-11-28T16:50:56Z lane removed: ~/.claude/foreman.lanes/T-6825
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6797 [CLEAN M, blocked, 2 steps] Batch: Wrapper sets outside the guard drift fr…; fastbuild.corpus and test_fast_equiv ke… — lesson: a flag after any wrapper hides the…
- T-6746 [FIX M, blocked, 8 steps] Batch: FIX: run.py reads core.TEST_OVERRIDES f…; FIX: sampo code: a criterion whose veri…; FIX: sampo code: the plan ga…
- T-6846 [FIX M, blocked, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merg…
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_builder_wide_check.py, plugin/tests/test_close_one_view.py, plugin/tests/test_close_own_change.py, plugin/tests/test_core.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/core.py, plugin/tests/test_core.py; re-ground the plan against them before editing
## Why not caught
none: no test had a full stop right before the next option marker; the NumberBeforeMarker tests now do
## Lessons
- A marker regex whose match consumes trailing whitespace hides the next marker: match the separator as a lookahead, and test a decimal or sentence-ending number before the next marker
## Files touched
- plugin/tests/test_plan_gate_reads.py
- plugin/lib/sampo/core.py
