---
id: T-8207
type: RESEARCH
tier: M
status: done
priority: normal
scope: [research/formal/]
depends_on: []
source: discovered
created: 2026-11-29T20:12:00Z
updated: 2026-11-30T03:32:39Z
asked: derived
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_lanes -k SpeedBrief, ! grep -q '^<<<<<<<' MASTER.md]
base: 02125930595c0c2fbbcc3c3df9fa04e8702f43f7
base_tree: 3637de06aeb9b112ae389784a80ef2c2268dcd34
predict_minutes: 7
predict_attempts: 1
plan0_at: 2026-11-29T23:18:26Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py]
builder_model: haiku
ptier: normal
ptier_why: claimed M; 675 files; 411 changed lines; no linked test for research/formal/.gitignore, research/formal/lanes-mut-cleanstopped.cfg, research/formal/lanes-mut-unlocked.cfg, 671 left out
verified: strong
unproven: [infra, research-uncited]
builder_returned: 2026-11-30T00:20:59Z
returned_tip: e71b2fd4c2772d4724aff3bbb3f50202ca510b25
review_tree: 7ac788d0e67b
deferred_to: T-8479
deferred_tree: 7ac788d0e67b
reviewed_tip: 29b30865a871d7bf04f858186ec112ac2834c0f2
accepted_tip: 29b30865a871d7bf04f858186ec112ac2834c0f2
accepted_at: 1795998292.0
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-30T03:29:44Z
---
# RESEARCH: a small formal model (TLA+ or Lean) of the lane, lease and train state machines, model-checked: no lane lost, no double land, every lease released, no trunk commit during a train
## Raw request
> RESEARCH: a small formal model (TLA+ or Lean) of the lane, lease and train state machines, model-checked: no lane lost, no double land, every lease released, no trunk commit during a train
## Interpretation
Reading 1: a TLA+ model of the lane, lease and train state machines, built from lanes.py, train.py and the lease code, checked by TLC for the four invariants, with each broken invariant filed as a FIX task. Reading 2: a Lean development proving the same invariants with no checker run. Reading 1 holds: the criteria name research/formal/lanes.tla first and require a recorded checker run, which Reading 2 would not produce.
## Assumptions (confidence)
## Acceptance criteria
- [x] research/formal/lanes.tla (or .lean) models launch, accept, park, recover, train, land and lease expiry, with the four invariants, and the checker's run is recorded — verify with `test -s research/formal/lanes.tla`
- [x] each invariant the checker breaks becomes a FIX task with the counterexample trace — verify with `./plugin/bin/fm task list --json`
## Non-goals
## Approach (options → choice → why)
1. use what exists: take the state names and transitions from lanes.py, train.py and the lease code as the model's source; fails if: the code's states drift from what the model transcribes, so the checker proves the wrong thing. 2. do less: model only land and lease expiry with the four invariants, leaving launch, accept, park and recover out; likely outcome: a fast check that misses the lane-loss cases the first invariant needs. 3. full bounded model of all listed transitions, small enough for a bounded TLC run; likely outcome: slower checking, but every listed transition is covered. Choice 3 (65%): the criteria list all transitions, and a bounded state space keeps the checker run short enough to repeat.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_train.py, plugin/tests/test_lane_train.py, plugin/lib/sampo/core.py; past FIXes T-5471, T-5472, T-5475, T-5906, T-6332.
## Execution prompt
## Steps
1. [x] model the states from lanes.py, train.py and the lease code
2. [x] check it and file what breaks
## Resume here
<!-- auto -->
- 2026-11-29T23:24:51Z step 1/2: model the states from lanes.py, train.py and the lease code
- git: foreman/T-8207; 1 uncommitted: research/formal/
- touched since last checkpoint: research/formal/states/26-11-29-17-24-18.626/ptrs_1, research/formal/states/26-11-29-17-24-18.626/ptrs_2, research/formal/states/26-11-29-17-24-18.626/ptrs_3, research/formal/states/26-11-29-17-24-20.273/lanes-0.st, research/formal/states/26-11-29-17-24-20.273/lanes-1.st, research/formal/states/26-11-29-17-24-20.273/lanes-10.st, research/formal/states/26-11-29-17-24-20.273/lanes-11.st, research/formal/states/26-11-29-17-24-20.273/lanes-12.st, research/formal/states/26-11-29-17-24-20.273/lanes-13.st, research/formal/states/26-11-29-17-24-20.273/lanes-14.st, research/formal/states/26-11-29-17-24-20.273/lanes-15.st, research/formal/states/26-11-29-17-24-20.273/lanes-2.st, research/formal/states/26-11-29-17-24-20.273/lanes-3.st, research/formal/states/26-11-29-17-24-20.273/lanes-4.st, research/formal/states/26-11-29-17-24-20.273/lanes-5.st
## Docs impact
research/formal/README.md: code map, abstractions, results and the counterexample
## Verification evidence
- (step 1) `test -s research/formal/lanes.tla && test -s research/formal/README.md` → exit 0 · (no output) [ran] [tree 3ec6ff49f6f3] [world c30dcdb9a4] (2026-11-29T23:26:41Z)
- (step 2) `sh research/formal/run.sh` → exit 0 · ✓ lanes-mut-unlocked: caught (Invariant CommitUnderTrainLock is violated) / ✓ lanes-mut-cleanstopped: caught (Invariant NoLaneLost is violated) [ran] [tree 3ec6ff49f6f3] [world c30dcdb9a4] (2026-11-29T23:26:49Z)
- (ac 1) `test -s research/formal/lanes.tla` → exit 0 · (no output) [ran] [tree 3ec6ff49f6f3] [world c30dcdb9a4] (2026-11-29T23:27:25Z)
- (ac 2) `./plugin/bin/fm task list --json` → exit 0 · ] / } [ran] [tree 3ec6ff49f6f3] [world c30dcdb9a4] (2026-11-29T23:27:25Z)
- `fm prove --infra` → exit 0 · pass     research/formal/run.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 3ec6ff49f6f3] [world c30dcdb9a4] (2026-11-29T23:27:25Z)
- (audit intent) `TLC on lanes.tla via run.sh: real model no error (659 distinct states; all invariants and both liveness properties hold); three seeded configs fail on their targeted invariants as expected; the NoLandedLost counterexample matches the recover() code path, filed as T-8355. No plugin code changed.` → the model covers the four asked invariants (no lost lane, no double land, leases released, no trunk commit under a foreign lock) and the lane/lease/train states [tree 3ec6ff49f6f3] (2026-11-29T23:27:25Z)
- (audit edge) `TLC on lanes.tla via run.sh: real model no error (659 distinct states; all invariants and both liveness properties hold); three seeded configs fail on their targeted invariants as expected; the NoLandedLost counterexample matches the recover() code path, filed as T-8355. No plugin code changed.` → a crash at each step of the land is covered by the Crash action and the nocrashrecovery counterexample [tree 3ec6ff49f6f3] (2026-11-29T23:27:25Z)
- (ac 1) `test -s research/formal/lanes.tla` → exit 0 · (no output) [ran] [tree 3ec6ff49f6f3976c0cb75ad5b7558cb12bc5d5be] [world c30dcdb9a4] (2026-11-30T00:22:28Z)
- (ac 2) `./plugin/bin/fm task list --json` → exit 0 · ] / } [ran] [tree 3ec6ff49f6f3976c0cb75ad5b7558cb12bc5d5be] [world c30dcdb9a4] (2026-11-30T00:22:28Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 3ec6ff49f6f3] (2026-11-30T00:23:08Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 3ec6ff49f6f3] (2026-11-30T00:23:09Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7ac788d0e67b] (2026-11-30T00:24:43Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7ac788d0e67b] (2026-11-30T00:24:43Z)
- (audit intent) `fm audit run (findings deferred to T-8479)` → ok [tree 7ac788d0e67b] (2026-11-30T00:24:44Z)
## Log
- 2026-11-29T20:12:00Z created
- 2026-11-29T20:39:01Z planning pass: fill refused: the reply has no entry for it
- 2026-11-29T21:11:25Z planning pass: wrote interpretation, approach from one model call
- 2026-11-29T22:12:42Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py
- 2026-11-29T23:18:24Z lane: ~/.claude/foreman.lanes/T-8207 on foreman/T-8207
- 2026-11-29T23:18:26Z focused
- 2026-11-29T23:18:26Z predicted from its closes: 7 min, 1 attempt(s)
- 2026-11-29T23:22:09Z scope: research/formal/ (the model and its TLC configs) is the RESEARCH deliverable; the model mirrors lanes.py, train.py and bus.py and changes no code
- 2026-11-29T23:26:11Z scope: research/formal/ (run.sh, .gitignore, README.md) is this task's own deliverable: the model, its runner, and the results
- 2026-11-29T23:27:06Z set scope=['research/formal/']
- 2026-11-29T23:27:37Z done
- 2026-11-29T23:27:47Z committed 8065456f66 (8 files)
- 2026-11-30T00:20:59Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T03:29:44Z merged foreman/T-8207 in merge train
- 2026-11-30T03:32:39Z lane removed: ~/.claude/foreman.lanes/T-8207
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- T-5098 [PERFORMANCE M, blocked, 1 steps] One verb flags reach only the classes that parsed that verb
- T-6158 [FEATURE M, done, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)… — lesson: Bookkeeping a builder does by hand …
- decision 2026-11-22: Brief urgent tasks with T-5774's lane code while trunk's sampo lane brief crashes on _defs
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/train.py; re-ground the plan against them before editing
## Decision
Recommendation: keep TLA+/TLC with run.sh as the re-runnable check; fix the recover() merged-stamp path (T-8355) so the code matches the model's Undo; would change if: a Lean proof of the same invariants is needed for an external audit.
## Lessons
- A crash mid-land leaves a lane stamped merged but off trunk; recover removes it without checking ancestry (T-8355)
## Files touched
- research/formal/lanes.tla
- research/formal/lanes-mut-cleanstopped.cfg
- research/formal/lanes-mut-unlocked.cfg
- research/formal/lanes-nocrashrecovery.cfg
- research/formal/lanes.cfg
- research/formal/lanes_TTrace_1795994530.bin
- research/formal/lanes_TTrace_1795994530.tla
- research/formal/lanes_TTrace_1795994532.bin
- research/formal/lanes_TTrace_1795994532.tla
- research/formal/lanes_TTrace_1795994533.bin
- research/formal/lanes_TTrace_1795994533.tla
- research/formal/lanes_TTrace_1795994534.bin
- research/formal/lanes_TTrace_1795994534.tla
- research/formal/states/26-11-29-17-22-10.516/lanes-0.st
- research/formal/states/26-11-29-17-22-10.516/lanes-1.st
- research/formal/states/26-11-29-17-22-10.516/lanes-10.st
- research/formal/states/26-11-29-17-22-10.516/lanes-11.st
- research/formal/states/26-11-29-17-22-10.516/lanes-12.st
- research/formal/states/26-11-29-17-22-10.516/lanes-13.st
- research/formal/states/26-11-29-17-22-10.516/lanes-14.st
- research/formal/states/26-11-29-17-22-10.516/lanes-15.st
- research/formal/states/26-11-29-17-22-10.516/lanes-2.st
- research/formal/states/26-11-29-17-22-10.516/lanes-3.st
- research/formal/states/26-11-29-17-22-10.516/lanes-4.st
- research/formal/states/26-11-29-17-22-10.516/lanes-5.st
- research/formal/states/26-11-29-17-22-10.516/lanes-6.st
- research/formal/states/26-11-29-17-22-10.516/lanes-7.st
- research/formal/states/26-11-29-17-22-10.516/lanes-8.st
- research/formal/states/26-11-29-17-22-10.516/lanes-9.st
- research/formal/states/26-11-29-17-22-10.516/lanes.st
