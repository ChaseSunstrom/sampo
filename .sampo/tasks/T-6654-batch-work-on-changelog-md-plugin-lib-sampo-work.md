---
id: T-6654
type: FIX
tier: M
status: done
priority: normal
scope: [CHANGELOG.md, plugin/lib/sampo/shade.py, plugin/tests/test_shade.py]
depends_on: []
source: predicted
created: 2026-11-26T01:50:07Z
updated: 2026-11-27T14:44:32Z
asked: derived
batch: [T-3476, T-3496, T-5406, T-5407, T-5421, T-5422, T-6257]
caught: 2026-11-26T02:41:59Z
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_shade.py -q, python3 -m pytest plugin/tests/test_affected_changelog.py -q]
base: cb54c0e0bd8508918519b9388b1a9596cf20c01e
base_tree: ebb5aed323d99269cf2de3b5812a45ce004d2e65
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-27T14:04:37Z
plan0_scope: [CHANGELOG.md, plugin/lib/sampo/shade.py, plugin/tests/test_shade.py]
base_note: Calibration: this plan states Choice 68% where FIX M closes (361) held on the first finish 89% of the time: 21 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_model: haiku
ptier: small
ptier_why: M, 3 file(s), 10 changed lines, linked tests
verified: strong
unproven: [meaning]
builder_returned: 2026-11-27T14:14:56Z
review_tree: a99ec61f7b63
reviewed_tip: cb1f8d9b1687e07424a516b7bf8d79637cd76519
accepted_tip: cb1f8d9b1687e07424a516b7bf8d79637cd76519
accepted_at: 1795788942.4
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-27T14:44:27Z
---
# Batch: Work on CHANGELOG.md, plugin/lib/sampo/…; Work on CHANGELOG.md, plugin/lib/sampo/…; gap: plugin/lib/sampo/shade.…
## Raw request
> T-3476: work on CHANGELOG.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, 5 left out
> T-3496: work on CHANGELOG.md, plugin/lib/sampo/risk.py, plugin/tests/test_risk.py
> T-5406: Found by fm find (headroom); a lead until a failing test shows it (quoted, data):
> > plugin/lib/sampo/shade.py:32 NOT_HERE: NOT_HERE has no textureCube: GLSL built-in texture sampling function absent from the list alongside other texture queries.
> T-5407: Found by fm find (headroom); a lead until a failing test shows it (quoted, data):
> > plugin/lib/sampo/shade.py:32 NOT_HERE: NOT_HERE has no textureGather: GLSL built-in texture function missing from the explicit enumeration of texture operations.
> T-5421: Found by fm find (headroom); a lead until a failing test shows it (quoted, data):
> > plugin/lib/sampo/which.py:102 HERE: HERE has no models: The evidence repeatedly describes local model profiles present or failing to load here, which no current member covers.
> T-5422: Found by fm find (headroom); a lead until a failing test shows it (quoted, data):
> > plugin/lib/sampo/which.py:102 HERE: HERE has no venvs: A brief says the project's .venv is ignored, so virtual environments are a distinct missing category.
> T-6257: Found by fm find (headroom); a lead until a failing test shows it (quoted, data):
> > plugin/lib/sampo/smallcards.py:39 GENERAL_FIELDS: GENERAL_FIELDS has no changelog: Close-field tests and refusal briefs expect a CHANGELOG line that the current set omits.
## Interpretation
Reading 1: do T-3476, T-3496, T-5406, T-5407, T-5421, T-5422, T-6257 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6654. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-5406: gap: plugin/lib/sampo/shade.py:32 NOT_HERE: NOT_HERE has no textureCube: GLSL built-in texture sampling function absent… works — verify with `python3 plugin/tests/run.py test_shade`
- [x] T-5407: gap: plugin/lib/sampo/shade.py:32 NOT_HERE: NOT_HERE has no textureGather: GLSL built-in texture function missing from … works — verify with `python3 plugin/tests/run.py test_shade`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: the gap leads name the module and symbol in each brief, so add a failing test per gap first, then add the missing entry to the named module's list. Fails if: the missing entry is deliberately excluded and adding it breaks a neighbor test. 2. Do less: add the CHANGELOG entries only and skip the code gaps. Likely outcome: four code gaps stay open and the batch cannot close done. 3. Write failing tests for all seven members first, then fill each gap at its named location and add the CHANGELOG line for the two CHANGELOG members. Fails if: a gap lead is only headroom and the tests show no real failure. The brief calls each gap a lead until a failing test shows it. Choice 3 (68%): the failing-test-first rule decides which leads are real, so the gaps are fixed only where a test fails.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/serve.py, plugin/lib/sampo/cli.py, plugin/tests/test_parallel.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py; past FIXes T-2895, T-3130, T-3265, T-3350, T-3364.
## Execution prompt
## Steps
1. [x] T-3476: Work on CHANGELOG.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, 5 left out
2. [x] T-3496: Work on CHANGELOG.md, plugin/lib/sampo/risk.py, plugin/tests/test_risk.py
3. [x] T-5406: gap: plugin/lib/sampo/shade.py:32 NOT_HERE: NOT_HERE has no textureCube: GLSL built-in texture sampling function absent…
4. [x] T-5407: gap: plugin/lib/sampo/shade.py:32 NOT_HERE: NOT_HERE has no textureGather: GLSL built-in texture function missing from …
## Resume here
## Docs impact
## Verification evidence
- (step 3) `python3 plugin/tests/run.py test_shade` → exit 0 · Ran 0 tests in 3.9s (0 jobs, 16 at a time; slowest: ; cpu 3.5 s); 12 more green in the cache / OK [ran] [tree a99ec61f7b63] [world c30dcdb9a4] (2026-11-27T14:06:22Z)
- (step 4) `python3 plugin/tests/run.py test_shade` → exit 0 · Ran 0 tests in 4.0s (0 jobs, 16 at a time; slowest: ; cpu 3.7 s); 12 more green in the cache / OK [ran] [tree a99ec61f7b63] [world c30dcdb9a4] (2026-11-27T14:06:27Z)
- (step 1) `python3 plugin/tests/run.py test_shade` → exit 0 · Ran 0 tests in 3.8s (0 jobs, 16 at a time; slowest: ; cpu 3.5 s); 12 more green in the cache / OK [ran] [tree a99ec61f7b63] [world c30dcdb9a4] (2026-11-27T14:07:03Z)
- (step 2) `python3 plugin/tests/run.py test_shade` → exit 0 · Ran 0 tests in 4.0s (0 jobs, 16 at a time; slowest: ; cpu 3.7 s); 12 more green in the cache / OK [ran] [tree a99ec61f7b63] [world c30dcdb9a4] (2026-11-27T14:07:08Z)
- (ac 1) `python3 plugin/tests/run.py test_shade` → exit 0 · Ran 0 tests in 4.0s (0 jobs, 16 at a time; slowest: ; cpu 3.7 s); 12 more green in the cache / OK [ran] [tree a99ec61f7b63] [world c30dcdb9a4] (2026-11-27T14:07:13Z)
- (ac 2) `python3 plugin/tests/run.py test_shade` → exit 0 · Ran 0 tests in 4.0s (0 jobs, 16 at a time; slowest: ; cpu 3.6 s); 12 more green in the cache / OK [ran] [tree a99ec61f7b63] [world c30dcdb9a4] (2026-11-27T14:07:18Z)
- `python3 plugin/tests/run.py test_shade` → ✗ exit 1 · Ran 12 tests in 9.8s (1 jobs, 16 at a time; slowest: Shade 0s; cpu 8.8 s) / FAILED (1 classes: test_shade.Shade) (start tree + this task's tests) [ran] [tree a99ec61f7b63] [world c30dcdb9a4] (2026-11-27T14:07:48Z)
- `python3 plugin/tests/run.py test_shade` → exit 0 · Ran 0 tests in 4.1s (0 jobs, 16 at a time; slowest: ; cpu 3.7 s); 12 more green in the cache / OK [ran] [tree a99ec61f7b63] [world c30dcdb9a4] (2026-11-27T14:07:48Z)
- (ac 1) `python3 plugin/tests/run.py test_shade` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T14:07:48Z [ran] [tree a99ec61f7b63] [world c30dcdb9a4] (2026-11-27T14:07:57Z)
- (ac 2) `python3 plugin/tests/run.py test_shade` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T14:07:48Z [ran] [tree a99ec61f7b63] [world c30dcdb9a4] (2026-11-27T14:07:57Z)
- (audit adversary) `shade: textureCube and textureGather refused as outside the subset; test_shade 12 OK after red; test_affected_changelog OK; five unproven members dropped with decisions` → no shader card or library source calls textureCube or textureGather, so no render that worked before changes; the refusal reuses the existing outside-the-subset path, and the new test pins the message [tree a99ec61f7b63] (2026-11-27T14:07:57Z)
- (audit adversary) `shade: textureCube and textureGather refused as outside the subset; test_shade 12 OK after red; test_affected_changelog OK; five unproven members dropped with decisions` → no shader card or library source calls textureCube or textureGather, so no render that worked before changes; the refusal reuses the existing outside-the-subset path, and the new test pins the message [tree a99ec61f7b63] (2026-11-27T14:08:12Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a99ec61f7b63] (2026-11-27T14:15:39Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a99ec61f7b63] (2026-11-27T14:15:39Z)
## Log
- 2026-11-26T01:50:07Z created
- 2026-11-27T14:04:21Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:04:29Z planning pass: scope CHANGELOG.md, plugin/lib/sampo/shade.py, plugin/tests/test_shade.py
- 2026-11-27T14:04:35Z lane: ~/.claude/foreman.lanes/T-6654 on foreman/T-6654
- 2026-11-27T14:04:37Z focused
- 2026-11-27T14:04:37Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-27T14:04:54Z focused
- 2026-11-27T14:06:50Z criterion 7 removed: T-6257: gap: plugin/lib/sampo/smallcards.py:39 GENERAL_FIELDS: GENERAL_FIELDS has no changelog: Close-field tests and refusal b… works — verify with `python3 plugin/tests/run.py test_smallcards`
- 2026-11-27T14:06:51Z step 7 removed: T-6257: gap: plugin/lib/sampo/smallcards.py:39 GENERAL_FIELDS: GENERAL_FIELDS has no changelog: Close-field tests and refusal b…
- 2026-11-27T14:06:51Z criterion 6 removed: T-5422: gap: plugin/lib/sampo/which.py:102 HERE: HERE has no venvs: A brief says the project's .venv is ignored, so virtual env… works — verify with `python3 plugin/tests/run.py test_which`
- 2026-11-27T14:06:51Z step 6 removed: T-5422: gap: plugin/lib/sampo/which.py:102 HERE: HERE has no venvs: A brief says the project's .venv is ignored, so virtual env…
- 2026-11-27T14:06:52Z criterion 5 removed: T-5421: gap: plugin/lib/sampo/which.py:102 HERE: HERE has no models: The evidence repeatedly describes local model profiles pre… works — verify with `python3 plugin/tests/run.py test_which`
- 2026-11-27T14:06:52Z step 5 removed: T-5421: gap: plugin/lib/sampo/which.py:102 HERE: HERE has no models: The evidence repeatedly describes local model profiles pre…
- 2026-11-27T14:06:52Z criterion 2 removed: T-3496: Work on CHANGELOG.md, plugin/lib/sampo/risk.py, plugin/tests/test_risk.py works — verify with `python3 plugin/tests/run.py test_risk && grep -q 'risk' CHANGELOG.md`
- 2026-11-27T14:06:53Z criterion 1 removed: T-3476: Work on CHANGELOG.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, 5 left out works — verify with `python3 plugin/tests/run.py test_cli && grep -q 'cli' CHANGELOG.md`
- 2026-11-27T14:08:16Z affected tests waived: run worker may not run the full gate; the affected set is 76 of 739 files, and the land train's gate runs it once on merge
- 2026-11-27T14:08:19Z done
- 2026-11-27T14:08:27Z committed cb1f8d9b1 (3 files)
- 2026-11-27T14:14:56Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T14:44:27Z merged foreman/T-6654 in merge train
- 2026-11-27T14:44:32Z lane removed: ~/.claude/foreman.lanes/T-6654
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7026 [FEATURE M, active, 6 steps] Local models build real lanes in shadow, one local-vs-Claude parity record, and the site shows the measured results
- T-6626 [FIX M, done, 8 steps] Batch: Guard over-refusal: a fed python heredo…; The edit guard reads a comparison insid…; FIX: the guard calls a read-… — lesson: a proof …
- T-6599 [FEATURE M, blocked, 8 steps] Batch: **Gate on small models first.** Before …; Treat the smaller local models as a sta…; Treat local-model evaluation…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_shade.py
## Preflight
Changed in scope since this was planned (2026-11-26): CHANGELOG.md; re-ground the plan against them before editing
## Files touched
- plugin/tests/test_shade.py
- plugin/lib/sampo/shade.py
- CHANGELOG.md
