---
id: T-4370
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T19:16:06Z
updated: 2026-11-11T20:05:54Z
base: 0af15742222a0ce8756a15aa2d2d8bec2e94e216
base_tree: 6be37fc0e5ec416833b42015298ffbf991d560ba
predict_minutes: 17
predict_attempts: 1
plan0_at: 2026-11-11T19:17:12Z
plan0_scope: []
accepted_at: 1794424713.7
lane_stop: merged 2026-11-11T19:53:04Z
verified: strong
unproven: [meaning]
lane_verified: 0b720f88c40f256093805c3d0e8214fc90a129ff
---
# FIX: the door gate (doors._tokens) reads a lone '/' in a step's prose as the filesystem…
## Raw request
> FIX: the door gate (doors._tokens) reads a lone '/' in a step's prose as the filesystem root: a step with a write verb and 'A / B' in its text (s8-047 goal-ruby-f44b59: Write the "Releasing / Decision" section into README.md) is classified a local one-way door naming '/', which no snapshot can cover, so sampo focus refuses the plan for a missing Undo line and sampo code ends the run; T-4282's reworded step kept the slash and was refused again. Every Sampo task with such a step is hit, not only sampo code. Probe: ~/.cache/claude-ops/scripts/door_probe.py (door local, paths ['/'], root True; the same step with 'and' is two-way)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a step with a write verb and a lone slash between two words ('Write the "Releasing / Decision" section into README.md') classifies two-way, and the gate asks for no Undo line — verify with `python3 plugin/tests/run.py test_judgment -k lone_slash`
- [x] a step that names the root as a path still classifies a local door with root set: a slash right after the destroy verb or ending the step ('delete /', 'wipe everything under /'), and a path such as /etc/hosts — verify with `python3 plugin/tests/run.py test_judgment -k names_the_root`
- [x] the door and judgment tests stay green — verify with `python3 plugin/tests/run.py test_judgment`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_judgment.py (DoorGate): lone_slash, names_the_root
2. [x] doors._tokens: a word that is only a slash, standing between two other words and not right after a destroy verb, is prose and yields nothing
## Resume here
## Docs impact
none: no verb, flag or file added; the change is one function's reading of a step
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_judgment -k lone_slash -k names_the_root` → exit 0 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: DoorGate 0s; cpu 0.9 s) / OK [ran] [tree 4307c89b4b20] [world c30dcdb9a4] (2026-11-11T19:17:52Z)
- (step 2) `python3 plugin/tests/run.py test_judgment -k lone_slash` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: DoorGate 0s; cpu 0.9 s) / OK [ran] [tree 4307c89b4b20] [world c30dcdb9a4] (2026-11-11T19:17:55Z)
- (ac 1) `python3 plugin/tests/run.py test_judgment -k lone_slash` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: DoorGate 0s; cpu 0.8 s) / OK [ran] [tree 4307c89b4b20] [world c30dcdb9a4] (2026-11-11T19:17:57Z)
- (ac 2) `python3 plugin/tests/run.py test_judgment -k names_the_root` → exit 0 · Ran 1 tests in 0.9s (1 jobs, 16 at a time; slowest: DoorGate 0s; cpu 0.7 s) / OK [ran] [tree 4307c89b4b20] [world c30dcdb9a4] (2026-11-11T19:17:58Z)
- (ac 3) `python3 plugin/tests/run.py test_judgment` → exit 0 · Ran 68 tests in 7.0s (37 jobs, 16 at a time; slowest: Followups 2s, DoorGate 2s, Reversals 2s; cpu 20.8 s; waited 9 s for a slot); 3 more green in the cache / OK [ran] [tree 4307c89b4b20] [world c30dcdb9a4] (2026-11-11T19:18:06Z)
- `python3 plugin/tests/run.py test_judgment -k lone_slash` → ✗ exit 1 · Ran 1 tests in 3.0s (1 jobs, 16 at a time; slowest: DoorGate 0s; cpu 2.8 s) / FAILED (1 classes: test_judgment.DoorGate) (start tree + this task's tests) [ran] [tree 4307c89b4b20] [world c30dcdb9a4] (2026-11-11T19:18:11Z)
- `python3 plugin/tests/run.py test_judgment -k lone_slash` → exit 0 · Ran 1 tests in 0.8s (1 jobs, 16 at a time; slowest: DoorGate 0s; cpu 0.6 s) / OK [ran] [tree 4307c89b4b20] [world c30dcdb9a4] (2026-11-11T19:18:11Z)
- (audit intent) `the diff read against the exam's refusal (s8-047 goal-ruby-f44b59) and the probe ~/.cache/claude-ops/scripts/door_probe.py: the step that was 'local, root' is two-way after the change; test_judgment whole green` → met: the prose slash names nothing, the gate marks no door and asks for no Undo line [tree 4307c89b4b20] (2026-11-11T19:18:33Z)
- (audit edge) `delete / · wipe everything under / · delete /. · move everything from / to the backup · /etc/hosts · a slash with an empty neighbour (a quote alone)` → holds: each still classifies a local door with the root flagged (fail closed); only a slash between two plain words is dropped, and a command in backticks never goes through this reader (the guard's own parse does) [tree 4307c89b4b20] (2026-11-11T19:18:33Z)
- (ac 1) `python3 plugin/tests/run.py test_judgment -k lone_slash` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: DoorGate 0s; cpu 0.8 s) / OK [ran] [tree 88d452901be6] [world c30dcdb9a4] (2026-11-11T19:56:43Z)
- (ac 2) `python3 plugin/tests/run.py test_judgment -k names_the_root` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: DoorGate 0s; cpu 0.8 s) / OK [ran] [tree 88d452901be6] [world c30dcdb9a4] (2026-11-11T19:56:43Z)
- (ac 3) `python3 plugin/tests/run.py test_judgment` → exit 0 · Ran 47 tests in 119.2s (26 jobs, 16 at a time; slowest: DoorGate 3s, Followups 2s, DoorPark.test_the_digest_counts_parks_and_asks_by_door 2s; cpu 19.7 s; waited 624 s for a slot); 45 more green in the [ran] [tree 88d452901be6] [world c30dcdb9a4] (2026-11-11T19:56:43Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b72447300)` → as recorded before the merge, after lane tip b72447300 [tree 88d452901be6] (2026-11-11T19:56:43Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b72447300)` → as recorded before the merge, after lane tip b72447300 [tree 88d452901be6] (2026-11-11T19:56:43Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b72447300)` → as recorded before the merge, after lane tip b72447300 [tree 88d452901be6] (2026-11-11T19:56:43Z)
## Log
- 2026-11-11T19:16:06Z created
- 2026-11-11T19:16:36Z planned: it has criteria and steps
- 2026-11-11T19:16:37Z lane: ~/.claude/foreman.lanes/T-4370 on foreman/T-4370
- 2026-11-11T19:17:12Z focused
- 2026-11-11T19:17:12Z predicted from its closes: 17 min, 1 attempt(s)
- 2026-11-11T19:53:04Z merged foreman/T-4370 in merge train
- 2026-11-11T19:56:58Z done
- 2026-11-11T19:57:04Z committed b585e99ef (1 file)
- 2026-11-11T19:57:07Z lane removed: ~/.claude/foreman.lanes/T-4370
- 2026-11-11T20:05:54Z verified: the full suite is green on 85a3a82a1, which contains 0b720f88c
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-4363 [FIX M, active, 4 steps] FIX: sampo code: 'fm focus refused the plan: T-0001 isn't planned enough to start:…
- T-4151 [FIX M, active, 3 steps] FIX: the session ran --help 605 times in 8,950 sampo calls (task ac 120, task finish 56,…
- decision 2026-11-05: [confidence: 90%] Snapshot before a one-way step: probe first: in a scratch CLAUDE_CONFIG_DIR, install foreman@foreman from a local marketplace copy…
- similar past tasks were L: consider --tier L
- the similar finished task took 9 steps
## Close fields
CHANGELOG: a lone slash between two words of a step ('Releasing / Decision') no longer reads as the filesystem root at the door gate, so sampo focus stops refusing such a plan for a missing Undo line; a slash after a destroy verb or a place word still names the root (T-4370)
TITLE: A lone slash in a step's prose is not the filesystem root (T-4370)
LESSON: A tokenizer that takes any word holding a slash as a path must say what a word that is only a slash means; test the gate with prose a planner writes, not only with paths.
NUMBERS: exam s8-047 (seed 8 goal, plan thinking): 1 of 12 runs ended on this refusal; s8-043 goal-c-e61e7e ended the same way
DOCS: none: no verb, flag or file added; the change is one function's reading of a step
## Why not caught
Every door test wrote its steps as commands or as prose naming real paths; none held punctuation a path reader could take for a path. T-4282 saw the same refusal (s8-043) and asked the model to reword the step, which kept the slash: the refusal's cause was read as the model's step, not as the gate's reading of it. test_judgment.DoorGate now holds prose slashes and the root named as a place.
## Measurements
exam s8-047 (seed 8 goal, plan thinking): 1 of 12 runs ended on this refusal; s8-043 goal-c-e61e7e ended the same way
## Lessons
- A tokenizer that takes any word holding a slash as a path must say what a word that is only a slash means; test the gate with prose a planner writes, not only with paths.
## Files touched
- plugin/lib/sampo/doors.py
- plugin/tests/test_judgment.py
