---
id: T-5323
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/measure.py, plugin/tests/test_measure_inputs.py, docs/map/files-lib-3.md, plugin/lib/sampo/rune.py, plugin/lib/sampo/cli.py, CHANGELOG.md, plugin/lib/sampo/scorecard.py]
depends_on: [T-5322, T-5005]
source: user
created: 2026-11-19T06:13:50Z
updated: 2026-11-26T08:45:02Z
parent: T-4336
big_key: long-measures
big_sig: 4ff693cc
harness_plan: big
builder_model: haiku
lane_branch: foreman/T-5323
base: 3b1e97d245cbc7ca6921f4351b3d4768c7aee7b8
base_tree: 815f8db1b0a9654ea6ef6bc3ad999a0b1c104925
predict_minutes: 29
predict_attempts: 1
plan0_at: 2026-11-25T19:32:51Z
plan0_scope: [plugin/lib/sampo/measure.py, plugin/tests/test_measure_inputs.py, docs/map/files-lib-3.md]
review_tree: de275e3fb050
ptier: normal
ptier_why: claimed M; 8 files; 399 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/measure.py, plugin/lib/sampo/rune.py, 1 left out
verified: ok
unproven: [docs, typed]
builder_returned: 2026-11-25T20:00:11Z
pilot_tip: cf09e2568866fe0905ce6f791b9b50244278ac75
pilot_code: 39d00cbaae73
pilot_ok: [adversary:cf09e2568866fe0905ce6f791b9b50244278ac75, edge:cf09e2568866fe0905ce6f791b9b50244278ac75]
changes_asked: lane-pilot
changes_asked_at: 2026-11-26T03:03:42Z
changes_asked_tree: de275e3fb050
pilot_outcome: exception
---
# sampo measure long-horizon-lead and long-horizon-graded read the graded long lines
## Raw request
> Child long-measures of T-4336 (The inputs): sampo measure long-horizon-lead and long-horizon-graded read the graded long lines
## Interpretation
T-4336's Design, the interfaces this child touches:
- note: relied on from T-4307, in a lane: T-5005 plugin/lib/sampo/measure.py, sampo measure NAME and its MEASURES registry; its readers take ledger events (land_train and ship_done only) and return seconds, the verb prints minutes, and it has no summary
- note: shared file plugin/lib/sampo/measure.py: T-4319 c1 (planned, not yet a task) plans the same project-reading entry in its own unit; T-4319 c4, T-4337 c4, T-4338 k5 and T-4316 h10b register more measures, which measures-feed snapshots with no change of its own
## Assumptions (confidence)
## Acceptance criteria
- [x] long-horizon-graded counts the graded long lines (tier long, foreman or plain, never a rune.smoke line) whose at falls in the window; long-horizon-lead is the foreman true done minus plain on the goals both answered for the newest pair in the window, as rune.long_row compares them, with no row when the window holds no such pair; each exits 1 past --max, under --min or with no row, and measure.summary returns the same numbers — verify with `python3 plugin/tests/run.py test_measure_inputs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): co-changes MASTER.md, plugin/lib/sampo/cli.py, plugin/tests/test_measure.py, plugin/tests/test_profile.py, plugin/lib/sampo/moonscale.py; past FIXes T-5472.
## Execution prompt
## Steps
1. [x] failing tests first in plugin/tests/test_measure_inputs.py with exam.jsonl long lines in a temp rune home: a Haiku line, a pair older than the window, a pair with no common goals
2. [x] the two readers in measure.py beside scorecard-past-bar with their unit in MEASURES, and the fmmeasure row in docs/map/files-lib-3.md names them
## Resume here
<!-- auto -->
- 2026-11-25T19:54:52Z steps 2/2 done
- git: foreman/T-5323; 6 uncommitted: CHANGELOG.md, docs/map/files-lib-3.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/measure.py, plugin/lib/sampo/rune.py, plugin/tests/test_measure_inputs.py
- touched since last checkpoint: plugin/lib/sampo/rune.py, plugin/tests/test_measure_inputs.py, plugin/lib/sampo/measure.py, plugin/lib/sampo/cli.py, docs/map/files-lib-3.md
- failures met: error: test_measure_inputs.py: patch does not apply
## Docs impact
docs/map/files-lib-3.md (T-5323 paragraph: default window, SIGNED, counts' unit, lazy rune); CHANGELOG.md (one line)
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_measure_inputs 2>&1 | tail -40` → ✗ exit 1 · Ran 14 tests in 25.8s (2 jobs, 16 at a time; slowest: TickInputs 1s, LongInputs 1s; cpu 21.6 s) / FAILED (1 classes: test_measure_inputs.LongInputs) [ran] [tree 6f6107db3b6e] [world c30dcdb9a4] (2026-11-25T19:35:13Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_measure_inputs test_measure 2>&1 | tail -40` → exit 0 · Ran 57 tests in 26.7s (8 jobs, 16 at a time; slowest: Measure 3s, Scenario.test_measure_a_module_of_four_classes 2s, Scenario.test_measure_one_class 2s; cpu 26.2 s; waited 5 s of 27 s wall for a slot (20%), 24 s summed over jobs) / OK [ran] [tree 7f4999f19bb0] [world c30dcdb9a4] (2026-11-25T19:36:26Z)
- (step 2) `timeout 900 python3 plugin/tests/run.py test_measure_inputs test_measure 2>&1 | tail -40` → exit 0 · Ran 57 tests in 26.7s (8 jobs, 16 at a time; slowest: Measure 3s, Scenario.test_measure_a_module_of_four_classes 2s, Scenario.test_measure_one_class 2s; cpu 26.2 s; waited 5 s of 27 s wall for a slot (20%), 24 s summed over jobs) / OK [ran] [tree 7f4999f19bb0] [world c30dcdb9a4] (2026-11-25T19:36:26Z)
- (step 1) `python3 plugin/tests/run.py test_measure_inputs` → red before the readers: 2 failed, 3 errored (unknown name 'long-horizon-lead' / 'long-horizon-graded' in the measure registry) [tree edaa4d436792] (2026-11-25T19:39:01Z)
- (step 2) `timeout 900 python3 plugin/tests/run.py test_measure_inputs test_measure 2>&1 | tail -40` → exit 0 · Ran 57 tests in 28.1s (7 jobs, 16 at a time; slowest: Scenario 4s, Measure 3s, ReviewCost 2s; cpu 26.1 s; waited 8 s of 28 s wall for a slot (30%), 27 s summed over jobs; left free slots to others: a priority run 2 s of 28 s wall) / OK [ran] [tree edaa4d436792] [world c30dcdb9a4] (2026-11-25T19:47:29Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_measure_inputs 2>&1 | grep -E "^(FAIL|ERROR):|^Ran|^OK|^FAILED" | head -20` → ✗ exit 1 · Ran 17 tests in 20.5s (2 jobs, 16 at a time; slowest: LongInputs 1s, TickInputs 1s; cpu 17.6 s) / FAILED (1 classes: test_measure_inputs.LongInputs) [ran] [tree c0384b835bb6] [world c30dcdb9a4] (2026-11-25T19:50:59Z)
- (audit intent) `sampo:fm-reviewer a3b81878b3a938f5e` → approve with nits, 1 finding [tree b4168284ec95] (2026-11-25T19:55:36Z)
- (audit adversary) `sampo:fm-reviewer a3b81878b3a938f5e` → approve with nits, 0 findings [tree b4168284ec95] (2026-11-25T19:55:36Z)
- (audit edge) `sampo:fm-reviewer a3b81878b3a938f5e` → approve with nits, 0 findings [tree b4168284ec95] (2026-11-25T19:55:36Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_measure_inputs 2>&1 | grep -E "^(FAIL|ERROR):|^Ran|^OK|^FAILED" | head -6` → ✗ exit 1 · Ran 18 tests in 22.0s (2 jobs, 16 at a time; slowest: LongInputs 2s, TickInputs 1s; cpu 18.6 s) / FAILED (1 classes: test_measure_inputs.LongInputs) [ran] [tree a1cba68dff7a] [world c30dcdb9a4] (2026-11-25T19:56:07Z)
- (step 2) `timeout 900 python3 plugin/tests/run.py test_measure_inputs test_measure 2>&1 | tail -40` → exit 0 · Ran 51 tests in 25.5s (6 jobs, 16 at a time; slowest: Scenario 3s, Measure 3s, LongInputs 1s; cpu 23.4 s); 10 more green in the cache / OK [ran] [tree 02c7c4e4ab58] [world c30dcdb9a4] (2026-11-25T19:56:37Z)
- (audit intent) `sampo:fm-reviewer, round 2 of audits/T-5323.review.md, on the fixed diff` → approve with nits: round 1's medium and lows fixed test-first; summary default window found and fixed test-first; no medium or high left [tree 02c7c4e4ab58] (2026-11-25T19:56:48Z)
- (audit edge) `sampo:fm-reviewer edge lens, round 2` → no finding: timestamps are UTC from c.now(), a malformed at is excluded, a missing exam.jsonl gives the no-row exit [tree 02c7c4e4ab58] (2026-11-25T19:56:49Z)
- (audit adversary) `sampo:fm-reviewer adversary lens, round 2 (no exec, auth, secrets or deserialization touched)` → ok: the os.unlink sink at measure.py is a fixed name under p.dir and its exceptions are swallowed; no new input path reaches a shell, URL or prompt [tree 02c7c4e4ab58] (2026-11-25T19:56:49Z)
- `timeout 900 python3 plugin/tests/run.py test_measure_inputs test_measure` → ✗ exit 1 · Ran 59 tests in 33.4s (6 jobs, 16 at a time; slowest: Measure 3s, ReviewCost 1s, LongInputs 1s; cpu 28.7 s); 4 more green in the cache / FAILED (3 classes: test_measure.Measure, test_measure_inputs.LongInputs, test_measure_inputs.TickInputs) (start tree + this task's tests) [ran] [tree 02c7c4e4ab58] [world c30dcdb9a4] (2026-11-25T19:58:09Z)
- `timeout 900 python3 plugin/tests/run.py test_measure_inputs test_measure` → exit 0 · Ran 4 tests in 17.8s (3 jobs, 16 at a time; slowest: Scenario 4s, FinishGaps 0s, FootprintRatchet 0s; cpu 15.1 s); 57 more green in the cache / OK [ran] [tree 02c7c4e4ab58] [world c30dcdb9a4] (2026-11-25T19:58:09Z)
- (ac 1) `python3 plugin/tests/run.py test_measure_inputs` → exit 0 · Ran 0 tests in 12.9s (0 jobs, 16 at a time; slowest: ; cpu 11.6 s); 18 more green in the cache / OK [ran] [tree 02c7c4e4ab58] [world c30dcdb9a4] (2026-11-25T19:58:38Z)
- (audit edge) `sampo:fm-reviewer x2 (intent, edge, adversary), round 2 approves with nits; the nits fixed test-first; focused suite test_measure_inputs test_measure green (51 + 10 cached); red→green proof on the start tree` → no finding; malformed at excluded, missing exam.jsonl gives the no-row exit [tree 02c7c4e4ab58] (2026-11-25T19:58:38Z)
- (audit edge) `sampo:fm-reviewer x2 (intent, edge, adversary), round 2 approves with nits; the nits fixed test-first; focused suite test_measure_inputs test_measure green (51 + 10 cached); red→green proof on the start tree` → no finding; malformed at excluded, missing exam.jsonl gives the no-row exit [tree 02c7c4e4ab58] (2026-11-25T19:59:14Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 02c7c4e4ab58] (2026-11-25T20:01:27Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 02c7c4e4ab58] (2026-11-25T20:01:27Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 02c7c4e4ab58] (2026-11-25T20:02:42Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 02c7c4e4ab58] (2026-11-25T20:02:42Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 02c7c4e4ab58] (2026-11-25T20:41:27Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 02c7c4e4ab58] (2026-11-25T20:41:27Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 02c7c4e4ab58] (2026-11-25T21:36:45Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 02c7c4e4ab58] (2026-11-25T21:36:45Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 02c7c4e4ab58] (2026-11-25T21:36:49Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 02c7c4e4ab58] (2026-11-25T21:36:49Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree de275e3fb050] (2026-11-25T21:38:01Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree de275e3fb050] (2026-11-25T21:38:01Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree de275e3fb050] (2026-11-26T03:04:51Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree de275e3fb050] (2026-11-26T03:04:51Z)
## Log
- 2026-11-19T06:13:50Z created
- 2026-11-19T06:20:20Z set depends_on=['T-5322', 'T-5005']
- 2026-11-25T19:32:43Z lane: ~/.claude/foreman.lanes/T-5323 on foreman/T-5323
- 2026-11-25T19:32:51Z focused
- 2026-11-25T19:32:51Z predicted from its closes: 29 min, 1 attempt(s)
- 2026-11-25T19:32:56Z focused
- 2026-11-25T19:35:26Z set scope=['plugin/lib/sampo/measure.py', 'plugin/tests/test_measure_inputs.py', 'docs/map/files-lib-3.md', 'plugin/lib/sampo/rune.py']
- 2026-11-25T19:35:27Z scope widened to plugin/lib/sampo/rune.py: long_row takes the window's lines (exam_rows, graded_long) so long-horizon-lead compares pairs exactly as rune.long_row does; no other rune change (T-5323)
- 2026-11-25T19:38:34Z set scope=['plugin/lib/sampo/measure.py', 'plugin/tests/test_measure_inputs.py', 'docs/map/files-lib-3.md', 'plugin/lib/sampo/rune.py', 'plugin/lib/sampo/cli.py', 'CHANGELOG.md']
- 2026-11-25T19:38:35Z scope widened to cli.py and CHANGELOG.md: the measure verb's help names the two long-horizon measures and the changelog records them (docs impact, as T-5322 did)
- 2026-11-25T19:57:12Z scope: plugin/lib/sampo/scorecard.py is T-5322's change carried in by the merge bc9bb0f5b, not edited by T-5323; it shows in the diff against main
- 2026-11-25T19:57:13Z set scope=['plugin/lib/sampo/measure.py', 'plugin/tests/test_measure_inputs.py', 'docs/map/files-lib-3.md', 'plugin/lib/sampo/rune.py', 'plugin/lib/sampo/cli.py', 'CHANGELOG.md', 'plugin/lib/sampo/scorecard.py']
- 2026-11-25T19:57:14Z follow-ups settled: f-5ac2f390 dropped
- 2026-11-25T19:57:14Z follow-ups settled: f-27560016 dropped
- 2026-11-25T19:59:28Z affected tests waived: affected set is 706 of 718 test files: measure.py is imported by most modules, so the close can't run them here; a sampo run worker's lane gates run once at its merge train, which runs the full check 
- 2026-11-25T19:59:35Z done
- 2026-11-25T19:59:47Z committed 7952f1049 (6 files)
- 2026-11-25T20:00:11Z fm run: its session returned; the lane pilot reviews it
- 2026-11-26T08:45:02Z lane removed: ~/.claude/foreman.lanes/T-5323 (branch foreman/T-5323 kept: not merged)
## Follow-ups captured
- [dropped: filed as T-6522] FIX: FIX: long_row picks the newest exam pair by file position, but sync.py merges exam.jsonl line by line across machines, so the newest pair can be an older run (T-5323 review) (f-5ac2f390 folded)
- [dropped: filed as T-6523] PERFORMANCE: PERFORMANCE: exam_rows reads all of exam.jsonl on every long-horizon measure call with no cap; cap it like the ledger's TAIL/MAXTAIL (T-5323 review) (f-27560016 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-5322 [FEATURE M, done, 2 steps] The hourly scorecard tick logs its rows and sampo measure scorecard-past-bar reads them in their own unit — lesson: A count measure nee…
- T-5098 [PERFORMANCE M, blocked, 1 steps] One verb flags reach only the classes that parsed that verb
- T-5129 [FEATURE M, planned, 2 steps] Steward measures: sampo measure steward-ms and steward-heldout
- decision 2026-11-14: [confidence: 90%] Snapshot before a one-way step: reproduce the refused close for a lane-built CLEAN task; failing tests in plugin/tests/test_lane_b…
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_ambient.py, plugin/tests/test_big_adopt.py, plugin/tests/test_board_export.py, plugin/tests/test_bookke…
## Preflight
Changed in scope since this was planned (2026-11-19): docs/map/files-lib-3.md, plugin/lib/sampo/measure.py; re-ground the plan against them before editing
## Lessons
- A count measure and its library summary must default the window and wording as their verb does: test the verb and summary with no flags, not only the explicit-window call
## Files touched
- plugin/tests/test_measure_inputs.py
- plugin/lib/sampo/rune.py
- plugin/lib/sampo/measure.py
- plugin/lib/sampo/cli.py
- docs/map/files-lib-3.md
- CHANGELOG.md
- plugin/lib/sampo/scorecard.py
- plugin/tests/test_measure.py
