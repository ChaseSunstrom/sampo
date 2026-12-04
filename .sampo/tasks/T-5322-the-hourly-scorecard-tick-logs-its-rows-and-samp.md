---
id: T-5322
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/scorecard.py, plugin/lib/sampo/measure.py, plugin/tests/test_measure_inputs.py, docs/map/files-lib-3.md]
depends_on: [T-3845, T-5005]
source: user
created: 2026-11-19T06:13:50Z
updated: 2026-11-25T19:44:20Z
parent: T-4336
big_key: scorecard-measure
big_sig: 511afe03
harness_plan: big
builder_model: haiku
base: 24690a86e98b0b05ddcde98cb9d6534c28a9ffdf
base_tree: b1871812987bce32bf96533f6c5842b2b11ca4d8
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-25T19:14:17Z
plan0_scope: [plugin/lib/sampo/scorecard.py, plugin/lib/sampo/measure.py, plugin/tests/test_measure_inputs.py, docs/map/files-lib-3.md]
review_tree: c7243fa6cc77
ptier: normal
ptier_why: claimed M; 6 files; 202 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/measure.py, plugin/lib/sampo/scorecard.py
verified: strong
unproven: [docs]
builder_returned: 2026-11-25T19:31:11Z
reviewed_tip: 78a4cf1ec9f7d8a1580b32c2b0f2bd4d7f62951f
accepted_tip: 78a4cf1ec9f7d8a1580b32c2b0f2bd4d7f62951f
accepted_at: 1795635162.1
pilot_outcome: accepted
lane_stop: merged 2026-11-25T19:44:07Z
---
# The hourly scorecard tick logs its rows and sampo measure scorecard-past-bar reads them in their own unit
## Raw request
> Child scorecard-measure of T-4336 (The inputs): The hourly scorecard tick logs its rows and sampo measure scorecard-past-bar reads them in their own unit
## Interpretation
T-4336's Design, the interfaces this child touches:
- note: relied on, in a lane: T-3845 plugin/lib/sampo/scorecard.py compute, drift and tick, called from the hourly tick in plugin/lib/sampo/night.py; its tick logs no ledger event, so nothing can read a past tick yet
- note: relied on from T-4307, in a lane: T-5005 plugin/lib/sampo/measure.py, sampo measure NAME and its MEASURES registry; its readers take ledger events (land_train and ship_done only) and return seconds, the verb prints minutes, and it has no summary
- note: shared file plugin/lib/sampo/measure.py: T-4319 c1 (planned, not yet a task) plans the same project-reading entry in its own unit; T-4319 c4, T-4337 c4, T-4338 k5 and T-4316 h10b register more measures, which measures-feed snapshots with no change of its own
## Assumptions (confidence)
## Acceptance criteria
- [x] a counted scorecard tick logs one scorecard_tick ledger event with each measure's value and the names past their bar, and a tick inside GAP_S logs none; sampo measure scorecard-past-bar prints the median count past bar over the window's ticks in its own unit and exits 1 past --max, under --min or with no tick in the window; measure.summary returns name, value, unit, count and note for it and for accept-to-live, which still reads minutes as before — verify with `python3 plugin/tests/run.py test_measure_inputs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): co-changes MASTER.md, plugin/lib/sampo/cli.py, plugin/tests/test_measure.py, plugin/tests/test_profile.py, plugin/lib/sampo/moonscale.py; past FIXes T-5472.
## Execution prompt
## Steps
1. [x] failing tests first in plugin/tests/test_measure_inputs.py with seeded scorecard_tick events in a temp state, and a tick run twice inside GAP_S
2. [x] scorecard.tick logs the event; a MEASURES entry that reads the project (p, since, until) in its own unit, measure.summary and the scorecard-past-bar reader; the fmmeasure row in docs/map/files-lib-3.md names the event and the units
## Resume here
## Docs impact
docs/map/files-lib-3.md: a continuation line under fmmeasure names the scorecard_tick event, scorecard-past-bar units, summary and the JSON median key
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_measure_inputs 2>&1 | tail -40` → ✗ exit 1 · Ran 6 tests in 18.6s (1 jobs, 16 at a time; slowest: TickInputs 1s; cpu 6.4 s) / FAILED (1 classes: test_measure_inputs.TickInputs) [ran] [tree 5d28a5f263d0] [world c30dcdb9a4] (2026-11-25T19:15:44Z)
- (step 1) `python3 plugin/tests/run.py test_measure_inputs` → ✗ exit 1 · Ran 6 tests in 14.0s (1 jobs, 16 at a time; slowest: TickInputs 1s; cpu 11.5 s) / FAILED (1 classes: test_measure_inputs.TickInputs) [ran] [tree 5d28a5f263d0] [world c30dcdb9a4] (2026-11-25T19:16:01Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_measure_inputs test_measure test_scorecard test_night test_cli 2>&1 | tail -15` → exit 0 · Ran 328 tests in 70.9s (109 jobs, 16 at a time; slowest: TaskLifecycle 23s, AuditPrep 10s, CaptureAndIntake 10s; cpu 139.7 s; waited 33 s of 71 s wall for a slot (47%), 316 s summed over jobs); 39 more green in the cache / OK [ran] [tree b5b53401b254] [world c30dcdb9a4] (2026-11-25T19:18:38Z)
- (step 2) `timeout 900 python3 plugin/tests/run.py test_measure_inputs test_measure test_scorecard test_night test_cli 2>&1 | tail -15` → exit 0 · Ran 328 tests in 70.9s (109 jobs, 16 at a time; slowest: TaskLifecycle 23s, AuditPrep 10s, CaptureAndIntake 10s; cpu 139.7 s; waited 33 s of 71 s wall for a slot (47%), 316 s summed over jobs); 39 more green in the cache / OK [ran] [tree b5b53401b254] [world c30dcdb9a4] (2026-11-25T19:18:38Z)
- (step 2) `python3 plugin/tests/run.py test_measure_inputs test_measure test_scorecard test_night test_cli` → exit 0 · Ran 27 tests in 38.6s (24 jobs, 16 at a time; slowest: Scenario 4s, Journey 3s, Sample 2s; cpu 33.8 s; waited 8 s of 39 s wall for a slot (20%), 84 s summed over jobs); 340 more green in the cache / OK [ran] [tree b5b53401b254] [world c30dcdb9a4] (2026-11-25T19:19:22Z)
- (ac 1) `python3 plugin/tests/run.py test_measure_inputs` → exit 0 · Ran 0 tests in 11.8s (0 jobs, 16 at a time; slowest: ; cpu 10.9 s); 8 more green in the cache / OK [ran] [tree 2f60cda2bf48] [world c30dcdb9a4] (2026-11-25T19:27:57Z)
- (step 2) `python3 plugin/tests/run.py test_measure_inputs test_measure test_scorecard test_night test_cli` → exit 0 · Ran 27 tests in 31.2s (24 jobs, 16 at a time; slowest: Scenario 4s, Journey 3s, Sample 2s; cpu 33.1 s); 342 more green in the cache / OK [ran] [tree 2f60cda2bf48] [world c30dcdb9a4] (2026-11-25T19:28:29Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_measure_inputs 2>&1 | tail -6` → exit 0 · Ran 8 tests in 2.2s (1 jobs, 16 at a time; slowest: TickInputs 1s; cpu 1.7 s) / OK [ran] [tree 2f60cda2bf48] [world c30dcdb9a4] (2026-11-25T19:28:35Z)
- (audit intent) `sampo:fm-reviewer, one pass` → Met: one scorecard_tick event per counted tick with each measure's value and the names past bar; none inside GAP_S; verb median in its own unit, exit 1 past --max, under --min, or with no tick; summary returns name/value/unit/count/note; accept-to-live still minutes. The pass found 4 issues (help text, error wording, truncated-read exit, outage counted as 0); all fixed and tested. [tree 2f60cda2bf48] (2026-11-25T19:28:46Z)
- (audit edge) `reviewer pass plus own checks` → Checked: no tick (empty ledger, truncated read), all-unreadable tick excluded, window cut, tick inside the gap, JSON keys (median_min kept for minutes, median for counts). test_measure_inputs: 8 tests uncached, green; test_measure, test_scorecard, test_night, test_cli green. [tree 2f60cda2bf48] (2026-11-25T19:28:46Z)
- (ac 1) `python3 plugin/tests/run.py test_measure_inputs` → exit 0 · Ran 0 tests in 12.1s (0 jobs, 16 at a time; slowest: ; cpu 10.9 s); 8 more green in the cache / OK [ran] [tree ffa4abca9e01] [world c30dcdb9a4] (2026-11-25T19:29:54Z)
- (audit intent) `sampo:fm-reviewer one pass (intent, edge) plus own tests; 4 findings fixed with tests` → met; help text and error wording fixed [tree ffa4abca9e01] (2026-11-25T19:29:54Z)
- (audit edge) `sampo:fm-reviewer one pass (intent, edge) plus own tests; 4 findings fixed with tests` → truncated read with no tick exits 1; outage tick excluded from the median [tree ffa4abca9e01] (2026-11-25T19:29:54Z)
- (audit intent) `sampo:fm-reviewer one pass (intent, edge) plus own tests; 4 findings fixed with tests` → met; help text and error wording fixed [tree ffa4abca9e01] (2026-11-25T19:30:28Z)
- (audit edge) `sampo:fm-reviewer one pass (intent, edge) plus own tests; 4 findings fixed with tests` → truncated read with no tick exits 1; outage tick excluded from the median [tree ffa4abca9e01] (2026-11-25T19:30:28Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree c7243fa6cc77] (2026-11-25T19:32:40Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c7243fa6cc77] (2026-11-25T19:32:40Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c7243fa6cc77] (2026-11-25T19:32:40Z)
## Log
- 2026-11-19T06:13:50Z created
- 2026-11-19T06:20:20Z set depends_on=['T-3845', 'T-5005']
- 2026-11-25T19:14:07Z lane: ~/.claude/foreman.lanes/T-5322 on foreman/T-5322
- 2026-11-25T19:14:17Z focused
- 2026-11-25T19:14:17Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-25T19:14:22Z focused
- 2026-11-25T19:22:50Z scope: plugin/lib/sampo/cli.py (the measure verb's help names scorecard-past-bar and its unit; a help string only) and plugin/tests/test_measure.py (its each-name smoke test expects exit 1 for the tick count on an empty ledger, the new rule)
- 2026-11-25T19:30:38Z affected tests waived: the lane's merge runs the full gate (sampo run / lane train) on this tree; the targeted tests here (test_measure_inputs, test_measure, test_scorecard, test_night, test_cli) are green
- 2026-11-25T19:30:44Z done
- 2026-11-25T19:30:52Z committed 78a4cf1ec (7 files)
- 2026-11-25T19:31:11Z fm run: its session returned; the lane pilot reviews it
- 2026-11-25T19:44:07Z merged foreman/T-5322 in merge train
- 2026-11-25T19:44:20Z lane removed: ~/.claude/foreman.lanes/T-5322
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5323 [FEATURE M, planned, 2 steps] sampo measure long-horizon-lead and long-horizon-graded read the graded long lines
- T-5098 [PERFORMANCE M, blocked, 1 steps] One verb flags reach only the classes that parsed that verb
- T-5235 [FEATURE S, planned, 2 steps] Foresight numbers in sampo measure, from ledger events that outlive the rows file
- decision 2026-11-08: [costly] T-3843: Kalevala's sessions run in the night's rounds and on demand (sampo kalevala step), not in the hourly tick, which stays model-free b…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_ambient.py, plugin/tests/test_big_adopt.py, plugin/tests/test_board_export.py, plugin/tests/test_bookke…
## Preflight
Changed in scope since this was planned (2026-11-19): docs/map/files-lib-3.md, plugin/lib/sampo/measure.py; re-ground the plan against them before editing
## Lessons
- A count measure needs its own unit and no-data rule: unreadable ticks are left out, and a missing tick exits 1 even with no bound, or an outage reads as a healthy zero
## Plan gaps
- failed first: step 1 failing tests first in plugin/tests/test_measure_inputs.py with seeded scorecard_tick events in a t…
## Files touched
- plugin/tests/test_measure_inputs.py
- plugin/lib/sampo/scorecard.py
- plugin/lib/sampo/measure.py
- plugin/tests/test_measure.py
- docs/map/files-lib-3.md
- plugin/lib/sampo/cli.py
