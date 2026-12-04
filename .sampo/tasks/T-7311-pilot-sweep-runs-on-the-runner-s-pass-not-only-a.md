---
id: T-7311
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/serve.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-11-27T10:49:20Z
updated: 2026-12-01T19:47:01Z
asked: derived
batched_in: T-8408
---
# Pilot sweep runs on the runner's pass, not only at a land's end; its rows keep the real reason
## Raw request
> Pilot sweep runs on the runner's pass, not only at a land's end; its rows keep the real reason
## Interpretation
Reading 1 (chosen): pilot-sweep.log last wrote 03:09 while lands run 1-2 h, so T-6588's settle (MEDIUM/LOW findings deferred, accepted) waits on the next land's end: a hand run of sampo lane pilot T-5365 settled it in 23 s. The sweep's rows also lose reasons (T-6707, T-7045, T-7047 'exception: Next: sampo next'). Reading 2 (ruled out): a cron/timer unit; the runner already passes every few seconds and is the general place (every repo, headless).
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo run's pass starts one detached pilot sweep (train._start_pilot_sweep, its lock) when a lane awaits review or a stamped MEDIUM/LOW tip would settle, at most every 10 min, so settles never wait for a land — verify with `python3 plugin/tests/run.py test_serve -k PilotSweepTick`
- [ ] a sweep child whose last stdout line is the 'Next:' footer gets its row's reason from its JSON answer, never 'Next: sampo next'; a move of the working tree with the same tip says the tree changed, not 'lane was at X, now X'; a settle row names its deferred findings, not '( on , N s)' — verify with `python3 plugin/tests/run.py test_lanepilot_fix -k SweepRow`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test_serve PilotSweepTick + test_lanepilot_fix SweepRow: red tests  <- CURRENT
2. [ ] serve: the pass calls train._start_pilot_sweep when lanepilot._awaiting is non-empty, rate-limited by a stamp file
3. [ ] lanepilot: _child_row reads the JSON answer line, not the last line; the moved message names a tree change; the settle row's lens/model fields
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T10:49:20Z created
- 2026-11-29T23:27:41Z batched into T-8408
## Follow-ups captured
- [ ] FIX: _kept_lanes raises LockTimeout out of the pool pass: a busy project lock past LOCK_WAIT ends the run's pool pass (serve.py _run_pool calls _kept_lanes with no try; the serial path at serve.py:3157 skips the pass) (f-cd9b4c7d discovered)
