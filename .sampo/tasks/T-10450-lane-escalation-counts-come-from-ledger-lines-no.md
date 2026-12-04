---
id: T-10450
type: CLEAN
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:57:52Z
updated: 2026-12-03T16:58:17Z
asked: derived
---
# Lane escalation counts come from ledger lines, not the overwritten pilot_escalated meta
## Raw request
> Lane escalation counts come from ledger lines, not the overwritten pilot_escalated meta
## Interpretation
Reading 1 (chosen): the lane-level escalation (the pilot_escalated brief meta set at lanepilot.py ~2715, popped on an unstamp ~2584 and at lane start in lanes.py ~1144) leaves no ledger line today, so its count is lost on every re-stamp; log it on the pilot_changes ledger line and add a helper counting a task's lane escalations from the ledger (and the busy-lock spool), while the meta stays the current view. Reading 2 (ruled out): count the existing pilot_escalate ledger lines, because those are per-lens haiku-to-sonnet model escalations and fix-round moves, a different thing from a lane hand-back to the lead.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A helper in lanepilot.py returns the number of lane escalations per task from ledger lines and stays correct after a stamp rewrite (unstamp or lane restart); the pilot_escalated current-view meta behaves as before — verify with `python3 plugin/tests/run.py test_lanepilot -k EscalationCounts`
## Non-goals
## Approach (options → choice → why)
Option 1: add an escalated flag to the pilot_changes event data and a helper beside _prior_rounds that counts those events per task since the lane's birth; likely outcome: counts survive any meta pop, one extra key in an existing line, no new event kind. Option 2: use-what-exists: reuse pilot_escalate lines; likely outcome: wrong, mixes lens model escalations with lane escalations and inflates counts. Option 3: do-less: keep the meta only and stop popping it; fails if: it breaks T-7667 (an escalation goes with the stamp it sits on) and sampo next would name a lane at a stale tip. Option 4: a new pilot_lane_escalate event kind; fails if: it needs a new ledger index kind and spool handling for no gain over a flag. Choice 1 (80%): smallest change that keeps the meta semantics and makes history derivable from the ledger.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first: EscalationCounts tests for a helper counting a task's lane escalations from ledger lines, surviving a pilot_unstamp and a lane restart that pop the meta, and the meta still set and cleared as before  <- CURRENT
2. [ ] Log the lane-level escalation in the ledger (an escalated flag on the pilot_changes line written where pilot_escalated is set) and add the helper beside _prior_rounds, reading the ledger and the busy-lock spool, after checking T-7667 intent that the meta goes with its stamp
3. [ ] Run test_lanepilot and the affected gates; confirm the meta current view (sampo next, serve, lanes) is untouched
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k EscalationCounts` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k EscalationCounts [ran] [world c30dcdb9a4] (2026-12-03T16:58:17Z)
## Log
- 2026-12-03T16:57:52Z created
## Follow-ups captured
