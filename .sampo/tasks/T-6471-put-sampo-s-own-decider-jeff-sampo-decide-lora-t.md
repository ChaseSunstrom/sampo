---
id: T-6471
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T17:37:23Z
updated: 2026-11-25T17:42:50Z
asked: derived
---
# Put Sampo's own decider (Jeff sampo-decide LoRA) to work. Today: trained once…
## Raw request
> FEATURE: put Sampo's own decider (Jeff sampo-decide LoRA) to work. Today: trained once 2026-11-04, never since; not served (port 8766 down; local models are banned on this machine since 2026-11-20); every live path excludes kind systemone, so only exam scoring calls it. Do: serve it on the JARVIS box, retrain from the lake with the 3 weeks since (incl. lane outcomes: model, effort, rounds, first-pass, cost), add a nightly retrain + held-out-project eval, then wire it in shadow (log its pick beside today's rule) for builder model/effort routing, direct-patch vs builder, intake type/tier and review finding classes; promote a decision only when shadow beats the rule on first-pass and dollars per landed lane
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
- 2026-11-25T17:37:23Z created
- 2026-11-25T17:42:50Z Jeff now served locally on 8766 by the sampo-jeff user service (T-6472); shadow wiring can call it directly
## Follow-ups captured
