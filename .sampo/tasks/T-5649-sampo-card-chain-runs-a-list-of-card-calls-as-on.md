---
id: T-5649
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:17Z
updated: 2026-12-01T04:24:08Z
done_in: T-6817
---
# `sampo card chain` runs a list of card calls as one call, so the lead or a local…
## Raw request
> FEATURE: `sampo card chain` runs a list of card calls as one call, so the lead or a local executor gets several cards' facts for one tool call
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: chain cards already load with cycle, missing-card, reference and depth refusal (callcards.py:153 _load_chain, :325 _cycle, :344 _link_chains, MAX_STEPS 8 and MAX_DEPTH 4 at :57) and run through _run_chain (:1110), but only as a stored card.json (one exists: plugin/cards/locate-function/card.json); cardauthor.KINDS is py and template only (cardauthor.py:26); nothing compiles a plan into a chain and no planner over cards exists (searches for symbolic planner and plan-to-chain found nothing); Smith plans are capped at 12 steps (T-4506).
> CONTEXT: tier M; the plan-to-chain compiler and the symbolic planner wait until inline chains have recorded calls
> DONE-WHEN: `sampo card chain --steps '[{"card":"py-outline","inputs":{"path":"a.py"}},{"card":"py-callers","inputs":{"name":"f"}}]'` runs the steps in order with typed hand-offs, stops at the first failure, prints each step's facts under one `--max-chars` budget and stores no card :: python3 plugin/tests/run.py test_callcards -k inline_chain
> DONE-WHEN: an inline chain over 8 steps, with a missing card, or naming a stored chain that cycles or nests past 4 is refused before anything runs :: python3 plugin/tests/run.py test_callcards -k inline_chain_refused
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
- 2026-11-22T06:07:17Z created
- 2026-11-26T01:51:34Z batched into T-6817
- 2026-12-01T04:24:08Z done in T-6817 (batch)
## Follow-ups captured
