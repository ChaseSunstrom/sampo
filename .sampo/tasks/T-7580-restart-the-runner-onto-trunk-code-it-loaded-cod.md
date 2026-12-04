---
id: T-7580
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-28T04:31:05Z
updated: 2026-11-28T04:48:17Z
asked: derived
base: e8af6d6206d350d631a880f52dfed979928a021e
base_tree: 9d08cf8a235e4f6aa6d51819faa0bcbafb907949
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-28T04:31:08Z
plan0_scope: []
ptier: small
ptier_why: claimed S
verified: strong
---
# Restart the runner onto trunk code: it loaded code at 16:47 and 22 merges (T-7195, T-7319 in serve.py) landed since
## Raw request
> Restart the runner onto trunk code: it loaded code at 16:47 and 22 merges (T-7195, T-7319 in serve.py) landed since
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the runner unit started after the last merge to foreman/build — verify with `python3 -I /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/runner_fresh.py`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] wait for the T-6560 session to end (at most 15 min), stop the unit, start it again under systemd-run --user with the same argv and properties
## Resume here
<!-- auto -->
- 2026-11-28T04:44:55Z steps 1/1 done
- git: foreman/build; 0 uncommitted
- failures met: runner started 0:0:0; newest sampo code on trunk 0:0:0
## Docs impact
## Verification evidence
- (step 1) `python3 -I /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/runner_fresh.py` → red as expected (exit 1) · runner started 16:47:41; newest sampo code on trunk 21:49:47 [ran] [tree 9d08cf8a235e] [world c30dcdb9a4] (2026-11-28T04:31:36Z)
- (step 1) `python3 -I /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/runner_fresh.py` → exit 0 · runner started 22:45:05; newest sampo code on trunk 21:49:47 [ran] [tree 9d08cf8a235e] [world c30dcdb9a4] (2026-11-28T04:47:56Z)
- (ac 1) `python3 -I /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/runner_fresh.py` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T04:47:56Z [ran] [tree 9d08cf8a235e] [world c30dcdb9a4] (2026-11-28T04:48:12Z)
- (audit edge) `self: restarted sampo-run-foreman only after the T-6560 session it was running had exited (waited on pid), so no live session was cut; the unit came back at 22:45:05 and resumed 10 kept lanes` → runner_fresh.py compares the unit's process start with the newest trunk commit touching plugin/lib/sampo: 22:45:05 vs 21:49:47, exit 0; this goes stale at the next merge, which T-7360 (re-exec at a pick round) fixes [tree 9d08cf8a235e] (2026-11-28T04:48:12Z)
- (audit self) `self: restarted sampo-run-foreman only after the T-6560 session it was running had exited (waited on pid), so no live session was cut; the unit came back at 22:45:05 and resumed 10 kept lanes` → no findings [tree 9d08cf8a235e] (2026-11-28T04:48:12Z)
## Log
- 2026-11-28T04:31:05Z created
- 2026-11-28T04:31:08Z focused
- 2026-11-28T04:31:08Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-28T04:31:15Z guard authorization added: system
- 2026-11-28T04:48:17Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7060 [FEATURE M, blocked, 4 steps] Sentinel: the lead knows of a pipeline breakage within seconds, at no token cost while healthy — lesson: Test fixtures must name the…
- T-6231 [FIX M, active, 3 steps] Baseline red after T-6184: 11 classes still fail on trunk 542a38fa7 (ship refused 00:23)
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- decision 2026-11-28: Merged-open tasks are never resumed or picked by the runner: they go to the land's close retry
