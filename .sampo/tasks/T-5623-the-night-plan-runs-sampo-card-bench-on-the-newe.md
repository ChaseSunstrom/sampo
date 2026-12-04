---
id: T-5623
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:16Z
updated: 2026-11-30T12:02:26Z
done_in: T-6813
---
# The night plan runs `sampo card bench` on the newest exam run after "model bench" (local…
## Raw request
> FEATURE: the night plan runs `sampo card bench` on the newest exam run after "model bench" (local model only) and files one summary row, so the on-versus-off verdict is tracked night over night with no Claude usage
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: night.py:135 plans "model bench" (`sampo exam models run --night`) and T-3930's gap scoreboard tracks every local profile against a Claude reference per night (`sampo exam --ref --sonnet --trend`); `sampo card bench` is in no night job (night.py:33 NAMES lists "cards grow", which is the small-playbook grid via smallcards, night.py:129-131, not calling cards). So a per-profile nightly duel exists and a per-card one does not; per-card local-vs-Claude needs ledger rows that do not exist yet. Zero lead tokens.
> CONTEXT: tier S
> DONE-WHEN: a night plan with a local model up and a saved exam run lists a "card bench" job after "model bench" and none when no model answers :: python3 plugin/tests/run.py test_night -k card_bench
> SKIP: the Claude arm and per-card promotion (Claude arms spend usage and per-card rows are empty)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
- the Claude arm and per-card promotion (Claude arms spend usage and per-card rows are empty)
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T06:07:16Z created
- 2026-11-26T01:51:32Z batched into T-6813
- 2026-11-30T12:02:26Z done in T-6813 (batch)
## Follow-ups captured
