---
id: T-5602
type: RESEARCH
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:16Z
updated: 2026-12-02T17:38:04Z
inferred_deps: [T-5584]
inferred_why: T-5584: named in its request
done_in: T-6751
---
# Lead autocompact at 50% instead of 75% (CLAUDE_AUTOCOMPACT_PCT_OVERRIDE): a one-day A/B…
## Raw request
> RESEARCH: Lead autocompact at 50% instead of 75% (CLAUDE_AUTOCOMPACT_PCT_OVERRIDE): a one-day A/B from session logs on tokens per closed task; the lead averages 184k context per call (estimated ~4M a day net). Measure offline only, no Claude benchmark runs (T-5584)
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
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
- 2026-11-22T06:07:16Z created
- 2026-11-26T01:50:58Z batched into T-6751
- 2026-12-02T17:38:04Z done in T-6751 (batch)
## Follow-ups captured
