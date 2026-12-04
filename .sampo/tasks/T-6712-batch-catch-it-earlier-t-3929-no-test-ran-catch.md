---
id: T-6712
type: FEATURE
tier: S
status: done
priority: normal
scope: [plugin/tests/test_accept_batch.py, plugin/tests/test_batch.py, plugin/tests/test_batch_edit.py, plugin/tests/test_finished_lanes_batch.py, plugin/tests/test_misses_catches.py, plugin/tests/test_smith_survey.py]
depends_on: []
source: followup
created: 2026-11-26T01:50:38Z
updated: 2026-11-28T22:26:56Z
asked: derived
batch: [T-4048, T-4473]
plan_verify: [python3 -I -m pytest plugin/tests/test_batch.py plugin/tests/test_batch_edit.py -q, python3 -I -m pytest plugin/tests/test_accept_batch.py plugin/tests/test_finished_lanes_batch.py -q, python3 -I -m pytest plugin/tests/test_misses_catches.py plugin/tests/test_smith_survey.py -q]
base: 0f47b5e9f6d6367c5e43a822928ea3834df9a6f7
base_tree: b8bbb600f4e9892cc028fd394d4998edbf0750d9
predict_minutes: 13
predict_attempts: 1
plan0_at: 2026-11-28T18:22:50Z
plan0_scope: [plugin/tests/test_accept_batch.py, plugin/tests/test_batch.py, plugin/tests/test_batch_edit.py, plugin/tests/test_finished_lanes_batch.py, plugin/tests/test_misses_catches.py, plugin/tests/test_smith_survey.py]
builder_model: haiku
ptier: trivial
ptier_why: tests only
verified: ok
unproven: [meaning]
builder_returned: 2026-11-28T18:35:09Z
returned_tip: d2d050bc0a630ce66fcd0d2f1563df980b336ccb
review_tree: 33490befc00f
pilot_reason: 
pilot_for: 2026-11-28T18:35:09Z
pilot_done_at: 2026-11-28T22:08:45Z
pilot_exc_tip: d2d050bc0a630ce66fcd0d2f1563df980b336ccb
pilot_exc_tries: 3
reviewed_tip: d2d050bc0a630ce66fcd0d2f1563df980b336ccb
accepted_tip: d2d050bc0a630ce66fcd0d2f1563df980b336ccb
accepted_at: 1795903724.7
pilot_outcome: accepted
pilot_done_for: 2026-11-28T18:35:09Z
pilot_done_tip: d2d050bc0a630ce66fcd0d2f1563df980b336ccb
lane_stop: merged 2026-11-28T22:26:54Z
---
# Batch: Catch it earlier (T-3929): no test ran …; Catch it earlier (T-4445): the survey, …
## Raw request
> T-4048: T-3929 (The night's local model bench hasn't run since at least 2026-11-06: two stop rules end the night before it. With a $0 limit the spend stop (night_usd >= limit) fires on the first job even though every job is free, and the 'moons grow'/'moons funnel' busy refusals (another funnel holds the moons store) count as failures, so the 2-failures breaker fires) wasn't caught before it shipped: no test ran the night loop at a 0 dollar limit or with a busy moons store; test_night now does both
> T-4473: T-4445 (FIX: sampo code loses the survey, dies on a cut reply, leaves a red tree at a stop, cuts a multi-line verify and drops the keep check over a bad TESTS line (re-measure pilot1c: local model 1 of 74)) wasn't caught before it shipped: the survey, cut-reply and verify tests scripted a model that behaves; none scripted a survey out of turns, a reply cut at the limit or a half command
## Interpretation
Reading 1: do T-4048, T-4473 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6712. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-4048: Catch it earlier (T-3929): no test ran the night loop at a 0 dollar limit or with a busy… works
- [x] T-4473: Catch it earlier (T-4445): the survey, cut-reply and verify tests scripted a model that… works
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] T-4048: Catch it earlier (T-3929): no test ran the night loop at a 0 dollar limit or with a busy…
2. [x] T-4473: Catch it earlier (T-4445): the survey, cut-reply and verify tests scripted a model that…
## Resume here
## Docs impact
## Verification evidence
- (step 1) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest test_night.NightStops` → exit 0 · <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3861866-c4_pl_3t/.runlock' mode='w' encoding='UTF-8'> / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/tmpf7606lg7/fhome/state/projects/app-748a31/night.lock' mode='w' encoding='UTF-8'> [ran] [tree e6465174bab6] [world c30dcdb9a4] (2026-11-28T18:23:49Z)
- (step 2) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest test_smith_survey test_smith_small.VerifyShape test_smith_parse.RestoreKeep test_models.Extras` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-4011275-y0xczr3h/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 0b218f44e280] [world c30dcdb9a4] (2026-11-28T18:29:14Z)
- (ac 1) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest test_night.NightStops` → exit 0 · <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-4084615-4t_5gzv2/.runlock' mode='w' encoding='UTF-8'> / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/tmpfmnbkwu1/fhome/state/projects/app-a8710e/night.lock' mode='w' encoding='UTF-8'> [ran] [tree 0b218f44e280] [world c30dcdb9a4] (2026-11-28T18:29:21Z)
- (ac 2) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest test_smith_survey test_smith_small.VerifyShape test_smith_parse.RestoreKeep test_models.Extras` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-4085310-lhitddh7/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 0b218f44e280] [world c30dcdb9a4] (2026-11-28T18:31:04Z)
- (ac 1) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest test_night.NightStops test_smith_survey test_smith_small.VerifyShape test_smith_parse.RestoreKeep test_models.Extras` → exit 0 · <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-25109-f8yslb4g/.runlock' mode='w' encoding='UTF-8'> / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/tmp8wr_rt6w/fhome/state/projects/app-7eaf1f/night.lock' mode='w' encoding='UTF-8'> [ran] [tree 0b218f44e280] [world c30dcdb9a4] (2026-11-28T18:33:28Z)
- (ac 2) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest test_night.NightStops test_smith_survey test_smith_small.VerifyShape test_smith_parse.RestoreKeep test_models.Extras` → exit 0 · <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-25109-f8yslb4g/.runlock' mode='w' encoding='UTF-8'> / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/tmp8wr_rt6w/fhome/state/projects/app-7eaf1f/night.lock' mode='w' encoding='UTF-8'> [ran] [tree 0b218f44e280] [world c30dcdb9a4] (2026-11-28T18:33:28Z)
- (audit self) `self: read smith.py card() (a read-only run refuses any card not marked read) and the survey tool list; the one edit is the stale expected tool set in test_smith_survey (adds card). The T-4048 night tests and the T-4473 survey, wrap, cut-reply and verify tests were already in the tree; mutation checks: reverting the paid-skip or busy-breaker night fix, or the cut-reply fix, turns them red. Batch-scope modules (test_batch, test_batch_edit, test_accept_batch, test_finished_lanes_batch, test_misses_catches): 97 tests OK` → no findings [tree 0b218f44e280] (2026-11-28T18:33:28Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 33490befc00f] (2026-11-28T22:08:39Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 33490befc00f] (2026-11-28T22:08:40Z)
## Log
- 2026-11-26T01:50:38Z created
- 2026-11-27T12:34:31Z planning pass: scope plugin/tests/test_accept_batch.py, plugin/tests/test_batch.py, plugin/tests/test_batch_edit.py, plugin/tests/test_finished_lanes_batch.py, plugin/tests/test_misses_catches.py, plugin/tests/test_smith_survey.py
- 2026-11-28T18:22:48Z lane: ~/.claude/foreman.lanes/T-6712 on foreman/T-6712
- 2026-11-28T18:22:50Z focused
- 2026-11-28T18:22:50Z predicted from its closes: 13 min, 1 attempt(s)
- 2026-11-28T18:23:06Z focused
- 2026-11-28T18:34:43Z done
- 2026-11-28T18:34:50Z committed d2d050bc0a (2 files)
- 2026-11-28T18:35:09Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T18:37:01Z lane pilot: budget: audit would spend about $0.14; today $130.73 of $130.00 is spent; or raise it: fm budget set --day N --because "<why>"
- 2026-11-28T19:31:01Z lane pilot: budget: audit would spend about $0.14; today $130.73 of $130.00 is spent; or raise it: fm budget set --day N --because "<why>"
- 2026-11-28T21:01:29Z lane pilot: budget: audit would spend about $0.14; today $130.73 of $130.00 is spent; or raise it: fm budget set --day N --because "<why>"
- 2026-11-28T22:26:54Z merged foreman/T-6712 in merge train
- 2026-11-28T22:26:56Z lane removed: ~/.claude/foreman.lanes/T-6712
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6681 [FIX M, active, 9 steps] Batch: Train smart blame (T-3602) blamed T-365…; FIX: merge train 4 left T-3931 out on a…; test_left_out prints a Resou…
- T-3929 [FIX S, done, 3 steps] The night's local model bench hasn't run since at least 2026-11-06: two stop rules end the night before it. With a $0 limit the spend stop …
- T-6707 [FIX M, active, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/tests/test_finished_lanes_batch.py; re-ground the plan against them before editing
## Files touched
- plugin/tests/test_smith_survey.py
