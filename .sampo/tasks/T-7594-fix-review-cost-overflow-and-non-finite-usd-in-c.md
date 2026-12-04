---
id: T-7594
type: FIX
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/cost.py, plugin/tests/test_cost.py]
depends_on: []
source: user
created: 2026-11-28T06:20:39Z
updated: 2026-12-03T06:11:08Z
asked: derived
base: 102d44808e2c1abddd928fb5a322226d5e5b7879
base_tree: 614299b92ddedc17b96fec1f5b96180087300dad
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-28T06:20:42Z
plan0_scope: []
plan_verify: [python3 -m py_compile plugin/lib/sampo/cost.py, python3 -m pytest plugin/tests/test_cost.py -q]
lane_branch: foreman/T-7594
builder_model: local
run_kept: ~/.claude/foreman.lanes/T-7594
paused_tree: 32a451d11893fd42b6ee881d5a5e0dbde073fa77
parked_tip: 102d44808e2c1abddd928fb5a322226d5e5b7879
parked_for: T-9765
builder: 2026-12-03T06:11:08Z
builder_local: jarvis
---
# FIX: review_cost overflow and non-finite usd in cost --vs-native (T-7146 review round 2)
## Raw request
> FIX: review_cost overflow and non-finite usd in cost --vs-native (T-7146 review round 2)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] vs-native does not crash or print Infinity on overflowing review usd; non-finite review usd leaves the lane reviewer usd unknown — verify with `.venv/bin/python -m pytest plugin/tests/test_cost.py -k review_cost_events`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] fix _review_add and _with_review in cost.py; test in VsNative
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_cost` → exit 0 · Ran 139 tests in 49.0s (33 jobs, 16 at a time; slowest: TurnWaste 5s, SessionStartAddonsInBudget 4s, PerLane 3s; cpu 56.0 s; waited 14 s of 49 s wall for a slot (28%), 118 s summed over jobs); 39 more green in the cache / OK [ran] [tree 32a451d11893] [world c30dcdb9a4] (2026-11-29T10:56:37Z)
- `python3 plugin/tests/run.py test_cost` → ✗ exit 1 · Ran 71 tests in 115.0s (9 jobs, 16 at a time; slowest: TaskCostCap 5s, TurnWaste 5s, SessionStartAddonsInBudget 4s; cpu 53.4 s; waited 69 s of 115 s wall for a slot (60%), 354 s summed over jobs); 107 more green in the cache / FAILED (1 classes: test_cost.VsNative) (start tree + this task's tests) [ran] [tree 32a451d11893] [world c30dcdb9a4] (2026-11-29T10:59:12Z)
- `python3 plugin/tests/run.py test_cost` → exit 0 · Ran 5 tests in 31.2s (4 jobs, 16 at a time; slowest: LocalReviewParity 1s, Readers 0s, Speed 0s; cpu 27.7 s); 173 more green in the cache / OK [ran] [tree 32a451d11893] [world c30dcdb9a4] (2026-11-29T10:59:12Z)
- (step 1) `.venv/bin/python -m pytest plugin/tests/test_cost.py -k review_cost -q` → exit 0 · .....                                                                    [100%] / 5 passed, 120 deselected in 0.73s [ran] [tree 32a451d11893] [world c30dcdb9a4] (2026-11-29T11:00:15Z)
- (step 1) `.venv/bin/python -m pytest plugin/tests/test_cost.py -k review_cost_events -q` → exit 0 · .                                                                        [100%] / 1 passed, 124 deselected in 0.41s [ran] [tree 32a451d11893] [world c30dcdb9a4] (2026-11-29T11:00:16Z)
- (step 1) `.venv/bin/python -m pytest plugin/tests/test_cost.py -k "review_cost_events or unknown_or_overflows" -q` → exit 0 · .                                                                        [100%] / 1 passed, 124 deselected in 0.38s [ran] [tree 32a451d11893] [world c30dcdb9a4] (2026-11-29T11:00:17Z)
- (step 1) `python3 -m pytest plugin/tests/test_cost.py -k "review_cost_events or unknown_or_overflows" -q` → exit 0 · .                                                                        [100%] / 1 passed, 124 deselected in 0.43s [ran] [tree 32a451d11893] [world c30dcdb9a4] (2026-11-29T11:00:41Z)
- (step 1) `python3 -m pytest plugin/tests/test_cost.py -k review_cost -q` → exit 0 · .....                                                                    [100%] / 5 passed, 120 deselected in 0.94s [ran] [tree 32a451d11893] [world c30dcdb9a4] (2026-11-29T11:00:43Z)
- (step 1) `python3 -m unittest discover -s plugin/tests -p test_cost.py -k review_cost` → exit 0 · Ran 5 tests in 1.198s / OK [ran] [tree 32a451d11893] [world c30dcdb9a4] (2026-11-30T16:45:31Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k review_cost` → ✗ exit 1 · Ran 5 tests in 14.8s (1 jobs, 16 at a time; slowest: VsNative 1s; cpu 7.4 s) / FAILED (1 classes: test_cost.VsNative) (start tree + this task's tests) [ran] [tree 32a451d11893] [world c30dcdb9a4] (2026-11-30T16:46:21Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k review_cost` → exit 0 · Ran 5 tests in 5.2s (1 jobs, 16 at a time; slowest: VsNative 2s; cpu 2.0 s) / OK [ran] [tree 32a451d11893] [world c30dcdb9a4] (2026-11-30T16:46:21Z)
- (step 1) `~/.local/bin/pytest plugin/tests/test_cost.py -q -k review_cost` → exit 0 · .....                                                                    [100%] / 5 passed, 120 deselected in 1.51s [ran] [tree 32a451d11893] [world c30dcdb9a4] (2026-11-30T16:47:00Z)
- (step 1) `~/.local/bin/pytest plugin/tests/test_cost.py -q` → exit 0 · ...............................................................          [100%] / 125 passed, 10 subtests passed in 26.70s [ran] [tree 32a451d11893] [world c30dcdb9a4] (2026-11-30T17:03:12Z)
- (ac 1) `.venv/bin/python -m pytest plugin/tests/test_cost.py -k review_cost_events` → ✗ exit 127 (never ran: command not found) · bash: line 1: .venv/bin/python: No such file or directory [ran] [world c30dcdb9a4] (2026-12-03T06:10:31Z)
## Log
- 2026-11-28T06:20:39Z created
- 2026-11-28T06:20:42Z focused
- 2026-11-28T06:20:42Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-28T06:20:49Z focused
- 2026-11-29T00:18:25Z lane removed: ~/.claude/foreman.lanes/T-7146
- 2026-11-29T10:52:44Z planning pass: scope plugin/lib/sampo/cost.py, plugin/tests/test_cost.py
- 2026-11-29T10:52:46Z lane: ~/.claude/foreman.lanes/T-7594 on foreman/T-7594
- 2026-11-29T10:52:47Z focused
- 2026-11-29T10:52:58Z focused
- 2026-11-29T11:01:17Z blocked: Fix done and verified: _finite no longer raises OverflowError on an int too big for a float (test_cost VsNative red->green; test_cost 125 green; pytest variants green via lane venv, venv removed). Uncommitted in this lane (plugin/lib/sampo/cost.py, plugin/tests/test_cost.py). Finish is refused only by one stale capability miss: my diagnostic command 'ls -d .venv ...; python3 -c import pytest; ...' whose exit status is nonzero, so it cannot pass honestly. Clear that miss (fm misses / or a green run of that text) then sampo task finish T-7594 --run 'python3 plugin/tests/run.py test_cost' --changelog ... --commit ...
- 2026-11-30T04:00:36Z reopened: plugin/tests/run.py changed since it was blocked
- 2026-11-30T16:43:35Z focused
- 2026-11-30T17:03:48Z blocked: Fix complete and verified, uncommitted in this lane (plugin/lib/sampo/cost.py _finite + test_cost.py regression test). Blocked only on the close gate: the brief's verify 'python3 -m pytest plugin/tests/test_cost.py -q' cannot run here (system python3 has no pytest module and no pip; sampo plugins find pytest has no match). Evidence: test_cost.py 125 passed under ~/.local/bin/pytest 9.2.0; unittest test_cost 125 OK; new test red on the old _finite (OverflowError on 10**400), green now (sampo task prove). To finish: make pytest importable by python3 (or confirm an alternative verify), then sampo task finish T-7594 with the changelog and commit lines.
- 2026-12-03T06:07:28Z lane removed: ~/.claude/foreman.lanes/T-7594 (branch foreman/T-7594 kept: not merged)
- 2026-12-03T06:09:12Z unblocked
- 2026-12-03T06:11:08Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7594.builder.md
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7146 [FIX S, done, 2 steps] sampo cost --vs-native shows a reviewer share for 8 of 34 lanes in 24 h, while the ledger holds 346 pilot review_cost events worth $51.97: …
- research T-5148-review: Verdict: changes needed. Verified by reading, then fixed with tests (129 tests green): [stale: docs/map/files-lib-3.md changed since it was writt…
- research native-bench-2026-11-27: Five tasks Sampo landed. Sampo arm: the runner's headless builder plus the pilot's reviewer and fixer, as they ran (lane transcripts an…
- decision 2026-11-28: [costly] Native arm of the 5-task benchmark: plain Claude Code on Opus 5.5 at high effort (the user's own default), safe mode, given the same pre-wo…
## Preflight
Changed in scope since this was planned (2026-11-28): plugin/lib/sampo/cost.py, plugin/tests/test_cost.py; re-ground the plan against them before editing
