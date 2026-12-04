---
id: T-5788
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-22T09:12:08Z
updated: 2026-12-03T03:18:18Z
carried_from: T-5591
carried_line: overlap with t-5593 (sampo wait, another planner's batch): t-5593's verb waits on one job id, pid or file condition for up to 570 s; pulse --wait waits on any change in the whole board for at most 170 s (the foreground limit). pulse does not take an id, pid or file condition, and does not raise task wait's default. if t-5593 lands first, pulse --wait reuses its poll-until-digest helper; if pulse lands first, t-5593 reuses pulse's digest loop. whichever builds second greps for the other's helper before writing its own. also not here: the stop-drive block and 'sampo next' one-line form (separate capture), killing or restarting jobs, any change to sampo jobs add/end behaviour, the board's jobs panel.
inferred_deps: [T-5593]
inferred_why: T-5593: named in its request
done_in: T-6808
---
# Left out of T-5591: OVERLAP with T-5593 (sampo wait, another planner's batch): T-5593's…
## Raw request
> Left out of T-5591 (Sampo pulse: one call shows load, disk, builders, lane land/train/verify/check/finish…): OVERLAP with T-5593 (sampo wait, another planner's batch): T-5593's verb waits on one job id, pid or file condition for up to 570 s; pulse --wait waits on ANY change in the whole board for at most 170 s (the foreground limit). Pulse does not take an id, pid or file condition, and does not raise task wait's default. If T-5593 lands first, pulse --wait reuses its poll-until-digest helper; if pulse lands first, T-5593 reuses pulse's digest loop. Whichever builds second greps for the other's helper before writing its own. Also not here: the Stop-drive block and 'sampo next' one-line form (separate capture), killing or restarting jobs, any change to sampo jobs add/end behaviour, the Board's jobs panel.
> 
> The request asked for this: "Replaces 457 lead poll turns (209 pgrep/ps turns, 256 KB) and the main sessions' for-loop polling (~3.6M a day across sessions)"
> The plan put it under Non-goals, so T-5591 closed without it. Build it, or drop it on purpose.
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T09:12:08Z created
- 2026-11-26T01:51:29Z batched into T-6808
- 2026-12-03T03:18:18Z done in T-6808 (batch)
## Follow-ups captured
