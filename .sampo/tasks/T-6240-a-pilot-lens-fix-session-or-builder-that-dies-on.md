---
id: T-6240
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T07:17:56Z
updated: 2026-11-26T01:50:54Z
asked: derived
batched_in: T-6742
---
# A pilot lens, fix session or builder that dies on the usage cap is recorded as capped, not as a verdict or a crash; at the reset a sweep retries every capped lane (pilot --retry, builder recover), with no hand chore
## Raw request
> A pilot lens, fix session or builder that dies on the usage cap is recorded as capped, not as a verdict or a crash; at the reset a sweep retries every capped lane (pilot --retry, builder recover), with no hand chore
## Interpretation
Builders already stop with cause usage_limit (lanes.py ~1465, recovered by hand after the reset). A pilot lens or a fix session (claude -p) that hits the cap instead returns a limit message that is read as a verdict or a crash: the lane is stamped changes_asked or exception and its tip spent, so after the reset nothing retries it and the lead does pilot --retry and lane recover by hand. Reading 1 (chosen): a capped run writes outcome capped and leaves the tip unspent; when budget's seven-day window resets, the drive or land sweep retries each capped pilot and recovers each usage_limit builder once. Reading 2: retry capped runs on a timer. Ruled out: retries during the cap spend nothing useful and fill the log.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a lens whose claude -p output says the usage limit was hit leaves the lane's stored outcome and tip unspent and writes outcome capped — verify with `python3 plugin/tests/run.py test_lanepilot -k Capped`
- [ ] after budget reports the weekly window reset, the land/drive sweep re-runs each capped pilot and recovers each capped builder once — verify with `python3 plugin/tests/run.py test_lanepilot -k CapResetSweep`
## Non-goals
## Approach (options → choice → why)
1) Detect the cap in the lens and fix-session output (the same text lanes.py's usage_limit cause reads, and the result's is_error/api error kind), record pilot_outcome capped with no stamp; keep the last seen seven_day resets_at in state; when it moves forward, a one-shot sweep runs pilot --retry on capped lanes and lane recover on usage_limit builders. Likely outcome: zero hand chores at a reset. 2) Do less: only stop stamping capped runs. Fails if: the lanes still wait for a hand retry, because the sweep only reviews returned lanes with no stamp after a new builder return. 3) A cron at the known reset hour. Fails if: the window moves (it is per account and shifts), and harness parity rules out a CC-only timer. 4) Use what exists: lanes' usage_limit cause and recovery_text, budget.rate_limits() and note_snapshot (seven_day resets_at), lanepilot._retry, lanes.recover, pilotsig.tick as the place a sweep starts. Likely outcome: one detector shared by builder and pilot, one reset check in tick. Choice: 1 built on 4 (80%). Risks and rollback: a non-cap error read as capped would hide a real crash (guard: match only the limit text or error kind, tested with a real sample); a reset sweep that starts many paid runs at once (bounded by the existing builder and load gates). Rollback: the detector's one constant; capped lanes fall back to exception as today.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: stub a claude -p run returning the limit message, assert outcome capped and no changes_asked stamp  <- CURRENT
2. [ ] reset sweep keyed on budget.rate_limits window change
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-23T07:17:56Z created
- 2026-11-26T01:50:54Z batched into T-6742
## Follow-ups captured
