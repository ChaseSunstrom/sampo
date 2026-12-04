---
id: T-9570
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-12-01T16:08:33Z
updated: 2026-12-01T18:27:00Z
asked: derived
base: d5715ab9743458fcf2531bdaf5cf6d454d35ee33
base_tree: 01a21726bd01d4a30f195d5b4b4c269cbba77979
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-01T16:08:56Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
builder_model: haiku
review_tree: a20572261a78
ptier: small
ptier_why: claimed S
verified: strong
builder_returned: 2026-12-01T17:08:25Z
returned_tip: 7fdc4426bc201778b48933b4df7e9072c6cc67e7
deferred_to: T-9602
deferred_tree: a20572261a78
reviewed_tip: 037e7338a004164f891eaf39b81e852f3b71b693
accepted_tip: 037e7338a004164f891eaf39b81e852f3b71b693
accepted_at: 1796145168.1
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-01T18:25:49Z
---
# fm lane resume refuses a lane whose only ignored file is Sampo's own ANDON.md note, or a .venv
## Raw request
> fm lane resume refuses a lane whose only ignored file is Sampo's own ANDON.md note, or a .venv
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] resume on a lane whose ignored files are only Sampo's ANDON.md note keeps the note at audits/ID.andon.md and resumes; a .venv counts as a recreatable cache — verify with `python3 plugin/tests/run.py test_lanes -k ResumeAndon`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test: resume refuses a lane holding only its ANDON.md note and one holding a .venv
2. [x] lanes.resume: drop ANDON.md from ignored when _andon_note holds, _keep_andon before the worktree remove and _restore_andon on failure, name the kept note in the output; .venv as a cache
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k ResumeAndon` → ✗ exit 1 · Ran 2 tests in 4.1s (1 jobs, 14 at a time; slowest: ResumeAndon 1s; cpu 2.0 s) / FAILED (1 classes: test_lanes.ResumeAndon) [ran] [tree 79d7856bb48a] [world c30dcdb9a4] (2026-12-01T16:10:50Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_lanes -k ResumeAndon 2>&1 | tail -30` → exit 0 · Ran 2 tests in 3.3s (1 jobs, 14 at a time; slowest: ResumeAndon 1s; cpu 2.3 s) / OK [ran] [tree 06364149bbf5] [world c30dcdb9a4] (2026-12-01T16:11:26Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k ResumeAndon` → exit 0 · Ran 2 tests in 3.1s (1 jobs, 14 at a time; slowest: ResumeAndon 1s; cpu 2.1 s) / OK [ran] [tree 06364149bbf5] [world c30dcdb9a4] (2026-12-01T16:11:36Z)
- `python3 plugin/tests/run.py test_lanes -k ResumeAndon` → ✗ exit 1 · Ran 2 tests in 33.8s (1 jobs, 14 at a time; slowest: ResumeAndon 1s; cpu 7.5 s; waited 22 s of 34 s wall for a slot (65%), 22 s summed over jobs) / FAILED (1 classes: test_lanes.ResumeAndon) (start tree + this task's tests) [ran] [tree 06364149bbf5] [world c30dcdb9a4] (2026-12-01T17:06:57Z)
- `python3 plugin/tests/run.py test_lanes -k ResumeAndon` → exit 0 · Ran 2 tests in 17.8s (1 jobs, 14 at a time; slowest: ResumeAndon 1s; cpu 2.2 s; waited 15 s of 18 s wall for a slot (82%), 15 s summed over jobs) / OK [ran] [tree 06364149bbf5] [world c30dcdb9a4] (2026-12-01T17:06:57Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ResumeAndon` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T17:06:57Z [ran] [tree 06364149bbf5] [world c30dcdb9a4] (2026-12-01T17:07:31Z)
- (audit self) `self: read the diff for the ANDON note (small regular file only, restored if git's removal refuses, note named in the task log), the .venv cache (secret-named files inside still refuse), and the resume path; NUMBERS: none: one regex alternative and one list filter on the resume path, no timed path changed. Full test_lanes + lane modules: 1911 run, 3 red on paths this diff does not touch (train.py ANDON gap, LocalBuilder Mock leak), captured as T-9599 and a follow-up on T-3606` → no findings [tree 06364149bbf5] (2026-12-01T17:07:31Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ResumeAndon` → exit 0 · Ran 2 tests in 5.5s (1 jobs, 14 at a time; slowest: ResumeAndon 2s; cpu 2.2 s) / OK [ran] [tree a279ad17e029dd79dfebc3398492da697d9f0b4c] [world c30dcdb9a4] (2026-12-01T17:08:34Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a279ad17e029] (2026-12-01T17:10:41Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a20572261a78] (2026-12-01T17:12:33Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a20572261a78] (2026-12-01T17:12:33Z)
- (audit adversary) `fm audit run (findings deferred to T-9602)` → ok [tree a20572261a78] (2026-12-01T17:12:34Z)
## Log
- 2026-12-01T16:08:33Z created
- 2026-12-01T16:08:53Z lane: ~/.claude/foreman.lanes/T-9570 on foreman/T-9570
- 2026-12-01T16:08:56Z focused
- 2026-12-01T16:08:56Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-01T16:09:14Z focused
- 2026-12-01T17:07:51Z done
- 2026-12-01T17:08:03Z committed 516a9986ae (3 files)
- 2026-12-01T17:08:25Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T18:25:49Z merged foreman/T-9570 in merge train
- 2026-12-01T18:27:00Z lane removed: ~/.claude/foreman.lanes/T-9570
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-9049 [FIX M, blocked, 9 steps] Bottlenecks round 2: union-file leases, merged-not-done closes, L briefs, andon brief check, trunk-red auto-fixer, ando… — lesson: A rat…
- T-5807 [FIX S, done, 1 steps] lane rm keeps a builder's untracked ANDON.md as a note instead of refusing the removal — lesson: A file a contract tells builders to write …
- T-8276 [FIX M, done, 8 steps] Batch: Sampo task step ID list adds a step nam…; Sampo lane rm ignores --dry: 'sampo lan…; T-6925 is status done while … — lesson: a cherry…
- decision 2026-11-30: T-9046: a hand close with only an ANDON.md note keeps it in audits/ and closes; the listed refusals are for lanes with real uncommitted edits
- similar finished tasks took 1–8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_brief.py, plug…
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Plan gaps
- failed first: step 1 failing test: resume refuses a lane holding only its ANDON.md note and one holding a .venv
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
