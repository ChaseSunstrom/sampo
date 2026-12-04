---
id: T-7319
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_parallel.py]
depends_on: []
source: discovered
created: 2026-11-27T11:13:38Z
updated: 2026-11-28T01:02:52Z
asked: derived
base: cb4c3fc835f4a6049791a2ee466ce2b594ca504a
base_tree: c55e82dad0b126da0215c141d9b93672fd93b262
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-28T00:09:52Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_parallel.py]
builder_model: haiku
ptier: small
ptier_why: claimed S
verified: strong
builder_returned: 2026-11-28T00:53:45Z
returned_tip: b669c6e18bdc4811f7b30c70a8a8459806f0395c
review_tree: 35e4ac9ebc54
reviewed_tip: b669c6e18bdc4811f7b30c70a8a8459806f0395c
accepted_tip: b669c6e18bdc4811f7b30c70a8a8459806f0395c
accepted_at: 1795827341.4
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-28T01:02:49Z
---
# Serial run path may start a deps-open or held head alone in the main checkout: cmd_run's _batch(p, b, skip, width) with running=None returns [head] for any head that is not free, so after the pool returns with no kept lane a head with open deps (or waiting on the user) runs as a batch of one
## Raw request
> Serial run path may start a deps-open or held head alone in the main checkout: cmd_run's _batch(p, b, skip, width) with running=None returns [head] for any head that is not free, so after the pool returns with no kept lane a head with open deps (or waiting on the user) runs as a batch of one
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a head with an open dependency is never started by the serial path — verify with `python3 plugin/tests/run.py test_parallel -k serial_head`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] prove it red with a deps-open head after an empty pool return, then skip a non-free head on the serial path naming why
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_parallel -k serial_head` → ✗ exit 1 · Ran 1 tests in 14.0s (1 jobs, 16 at a time; slowest: Parallel 3s; cpu 7.6 s) / FAILED (1 classes: test_parallel.Parallel) (start tree + this task's tests) [ran] [tree 59d86f66ca9e] [world c30dcdb9a4] (2026-11-28T00:34:29Z)
- (step 1) `python3 plugin/tests/run.py test_parallel -k serial_head` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: Parallel 1s; cpu 1.6 s) / OK [ran] [tree 59d86f66ca9e] [world c30dcdb9a4] (2026-11-28T00:34:29Z)
- (step 1) `python3 plugin/tests/run.py test_parallel -k serial_head` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: Parallel 1s; cpu 1.6 s) / OK [ran] [tree 59d86f66ca9e] [world c30dcdb9a4] (2026-11-28T00:34:34Z)
- (ac 1) `python3 plugin/tests/run.py test_parallel -k serial_head` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: Parallel 1s; cpu 1.6 s) / OK [ran] [tree 6f0941a5b6c5] [world c30dcdb9a4] (2026-11-28T00:37:45Z)
- (audit self) `self: diff read; a deps-open serial head is skipped; the pool path and focused tasks are unchanged; test_parallel + test_serve + run/night/drill/recover/unattended/lanepilot/panic/pilotsig/steer/recover_cause (988) green` → no findings [tree 6f0941a5b6c5] (2026-11-28T00:37:45Z)
- `python3 plugin/tests/run.py test_parallel -k serial_head` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T00:37:45Z [ran] [tree 6f0941a5b6c5] [world c30dcdb9a4] (2026-11-28T00:38:08Z)
- (audit self) `self: diff read; a deps-open serial head is skipped; the pool path and focused tasks are unchanged; test_parallel + test_serve + run/night/drill/recover/unattended/lanepilot/panic/pilotsig/steer/recover_cause (988) green` → no findings [tree 6f0941a5b6c5] (2026-11-28T00:38:08Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 35e4ac9ebc54] (2026-11-28T00:55:34Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 35e4ac9ebc54] (2026-11-28T00:55:34Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 35e4ac9ebc54] (2026-11-28T00:55:35Z)
## Log
- 2026-11-27T11:13:38Z created
- 2026-11-28T00:09:47Z lane: ~/.claude/foreman.lanes/T-7319 on foreman/T-7319
- 2026-11-28T00:09:52Z focused
- 2026-11-28T00:09:52Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-28T00:10:12Z focused
- 2026-11-28T00:38:13Z affected tests waived: affected set is 78 files (~4178 s), over the 1500 s close limit; the 988 adjacent tests above ran green here, and the full gate runs at the lane train merge
- 2026-11-28T00:38:17Z done
- 2026-11-28T00:38:25Z committed b669c6e18 (3 files)
- 2026-11-28T00:53:45Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T01:02:49Z merged foreman/T-7319 in merge train
- 2026-11-28T01:02:52Z lane removed: ~/.claude/foreman.lanes/T-7319
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7467 [FIX M, done, 3 steps] Runner deadlock: lanes off the land path hold files, and a file-held head stalls the whole pool — lesson: a hold that waits on another acto…
- T-6409 [FIX S, done, 1 steps] Sampo run is broken both ways on the real queue (484 tasks): --parallel 2 logged one…
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- decision 2026-11-27: A gapped head is skipped in _run_pool when no serve is running, so cmd_run cannot re-pick it forever
- similar finished tasks took 1–3 steps
- start here (files T-7467 touched): plugin/lib/sampo/serve.py, plugin/tests/test_serve.py
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_serve.py
## Preflight
Changed in scope since this was planned (2026-11-27): plugin/lib/sampo/serve.py; re-ground the plan against them before editing
## Files touched
- plugin/tests/test_parallel.py
- plugin/lib/sampo/serve.py
