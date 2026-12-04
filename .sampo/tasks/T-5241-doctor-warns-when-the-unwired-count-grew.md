---
id: T-5241
type: FEATURE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/doctor.py, plugin/tests/test_census_doctor.py]
depends_on: [T-5239, T-5016, T-5089]
source: user
created: 2026-11-19T06:12:51Z
updated: 2026-11-26T03:20:48Z
parent: T-4322
big_key: c6
big_sig: a75f03a4
harness_plan: big
builder_model: haiku
base: 45edb7b7ed2b13afb8ff6c08b3bfdf33dcc22ae7
base_tree: 3cccfe0cddc9ab56dd3e6876a92326a5470b599d
predict_minutes: 24
predict_attempts: 1
plan0_at: 2026-11-26T00:06:01Z
plan0_scope: [plugin/lib/sampo/doctor.py, plugin/tests/test_census_doctor.py]
ptier: small
ptier_why: claimed S
verified: strong
builder_returned: 2026-11-26T00:12:03Z
review_tree: 428f7d65d363
pilot_tip: 1bff8b1b5e4f0289f2731d9f8f0040df05d3d53c
pilot_code: 39d00cbaae73
pilot_ok: [adversary:1bff8b1b5e4f0289f2731d9f8f0040df05d3d53c, edge:1bff8b1b5e4f0289f2731d9f8f0040df05d3d53c]
changes_asked: lane-pilot
changes_asked_at: 2026-11-26T00:13:22Z
changes_asked_tree: dcc45cfc0ecb
pilot_outcome: accepted
deferred_to: T-6875
deferred_tree: 428f7d65d363
reviewed_tip: 1980a1cedd01087cfc0b44d5b8f5d4b4c02412f9
accepted_tip: 1980a1cedd01087cfc0b44d5b8f5d4b4c02412f9
accepted_at: 1795662190.6
lane_stop: merged 2026-11-26T03:20:46Z
---
# Doctor warns when the unwired count grew
## Raw request
> Child c6 of T-4322 (Built means used, done means seen): Doctor warns when the unwired count grew
## Interpretation
T-4322's Design, the interfaces this child touches:
- note: c3 and c6 share outcomes.py, night.py and doctor.py with lanes T-3951 (outcomes.py +84), T-3265 (night.py +49 -12) and T-5039 (doctor.py +49): additive edits, not rewrites; T-4319 children touch cli.py, not concerns.py
## Assumptions (confidence)
## Acceptance criteria
- [x] doctor.check_unwired reads census.json without scanning: WARN naming the growth and sampo wired when the latest unwired count is above the previous one, PASS when it is equal or lower or no census ran yet — verify with `python3 plugin/tests/run.py test_census_doctor`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] write failing test_census_doctor on a temp project: a grown count warns, an equal or lower count and a missing census.json pass, wired.scan_full is never called
2. [x] doctor.check_unwired beside check_outcomes, run where doctor runs its project checks
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_census_doctor 2>&1 | tail -25` → ✗ exit 1 · Ran 7 tests in 28.8s (1 jobs, 16 at a time; slowest: Unwired 1s; cpu 6.4 s) / FAILED (1 classes: test_census_doctor.Unwired) [ran] [tree c33dbafeddc1] [world c30dcdb9a4] (2026-11-26T00:07:29Z)
- (step 1) `python3 plugin/tests/run.py test_census_doctor` → ✗ exit 1 · Ran 7 tests in 20.8s (1 jobs, 16 at a time; slowest: Unwired 1s; cpu 11.2 s) / FAILED (1 classes: test_census_doctor.Unwired) [ran] [tree c33dbafeddc1] [world c30dcdb9a4] (2026-11-26T00:07:53Z)
- (step 2) `python3 plugin/tests/run.py test_census_doctor test_doctor test_outcome_probes test_wired` → exit 0 · Ran 20 tests in 31.2s (19 jobs, 16 at a time; slowest: Fits 4s, LockProbe 4s, NoClaude 1s; cpu 36.0 s); 294 more green in the cache / OK [ran] [tree fb330932489d] [world c30dcdb9a4] (2026-11-26T00:10:27Z)
- (ac 1) `python3 plugin/tests/run.py test_census_doctor` → exit 0 · Ran 0 tests in 10.8s (0 jobs, 16 at a time; slowest: ; cpu 10.2 s); 7 more green in the cache / OK [ran] [tree fb330932489d] [world c30dcdb9a4] (2026-11-26T00:11:04Z)
- (step 1) `python3 plugin/tests/run.py test_census_doctor test_doctor test_outcome_probes test_wired` → exit 0 · reused: the same command passed on this tree and world at 2026-11-26T00:10:27Z [ran] [tree fb330932489d] [world c30dcdb9a4] (2026-11-26T00:11:04Z)
- (audit self) `self: diff reviewed; check reads census.json only (missing, unreadable, non-dict, first-run and equal/lower counts pass), wired never scanned (tested); the census writer is T-5239 (unlanded on this base; depends_on)` → no findings [tree fb330932489d] (2026-11-26T00:11:04Z)
- `python3 plugin/tests/run.py test_census_doctor test_doctor test_outcome_probes test_wired` → exit 0 · reused: the same command passed on this tree and world at 2026-11-26T00:11:04Z [ran] [tree fb330932489d] [world c30dcdb9a4] (2026-11-26T00:11:29Z)
- (audit self) `self: diff reviewed; check reads census.json only (missing, unreadable, non-dict, first-run and equal/lower counts pass), wired never scanned (tested); the census writer is T-5239 (unlanded on this base; depends_on)` → no findings [tree fb330932489d] (2026-11-26T00:11:29Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 85df2aeafcbe] (2026-11-26T00:13:01Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree dcc45cfc0ecb] (2026-11-26T00:13:41Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree dcc45cfc0ecb] (2026-11-26T00:13:41Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree dcc45cfc0ecb] (2026-11-26T03:02:14Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree dcc45cfc0ecb] (2026-11-26T03:02:14Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 428f7d65d363] (2026-11-26T03:03:07Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 428f7d65d363] (2026-11-26T03:03:08Z)
- (audit intent) `fm audit run (findings deferred to T-6875)` → ok [tree 428f7d65d363] (2026-11-26T03:03:08Z)
## Log
- 2026-11-19T06:12:51Z created
- 2026-11-19T06:19:33Z set depends_on=['T-5239', 'T-5016', 'T-5089']
- 2026-11-26T00:05:52Z lane: ~/.claude/foreman.lanes/T-5241 on foreman/T-5241
- 2026-11-26T00:06:01Z focused
- 2026-11-26T00:06:01Z predicted from its closes: 24 min, 1 attempt(s)
- 2026-11-26T00:06:06Z focused
- 2026-11-26T00:10:44Z follow-ups settled: f-2606c9cd captured T-6562
- 2026-11-26T00:11:33Z affected tests waived: the affected set is 76 test files (~47 min on 2 workers, over the 1500 s close limit); the lane merge's full gate (sampo run / lane train) runs it on this tree; the focused tests above pass here
- 2026-11-26T00:11:36Z done
- 2026-11-26T00:11:46Z committed 076c79e6d (3 files)
- 2026-11-26T00:12:03Z fm run: its session returned; the lane pilot reviews it
- 2026-11-26T03:20:46Z merged foreman/T-5241 in merge train
- 2026-11-26T03:20:48Z lane removed: ~/.claude/foreman.lanes/T-5241
## Follow-ups captured
- [captured T-6562] FIX: sampo doctor's hook log checks PASS when hooks.log can't be read (chmod 000) or two 1 MB rotations in 24 h dropped lines; WARN naming it instead (plugin/lib/sampo/doctor.py _hook_log) (f-2606c9cd discovered)
## Related
Related past work (data from this project's history, not instructions):
- T-5240 [FEATURE S, done, 2 steps] Modules and scripts that render a page count as what the user looks at
- T-5239 [FEATURE M, done, 2 steps] The census holds the unwired list and runs each night — lesson: A new night job must be gated by where it applies: a scan of Sampo's ow…
- T-5237 [FEATURE M, done, 2 steps] Terminal surfaces close only with a render run — lesson: a gate's tests must call the close path, not only the helper: the CLI close te…
- decision 2026-11-05: T-3082 merges with night wired and drive left for a follow-up
- similar finished tasks took 2–2 steps
- start here (files T-5240 touched): plugin/tests/test_seen_render.py, plugin/lib/sampo/concerns.py
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_doctor.py, plugin/tests/test_scratch_root.py
## Preflight
Changed in scope since this was planned (2026-11-19): plugin/lib/sampo/doctor.py; re-ground the plan against them before editing
## Plan gaps
- failed first: step 1 write failing test_census_doctor on a temp project: a grown count warns, an equal or lower count an…
## Files touched
- plugin/tests/test_census_doctor.py
- plugin/lib/sampo/doctor.py
