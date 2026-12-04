---
id: T-5952
type: PERFORMANCE
tier: L
status: blocked
priority: normal
scope: []
depends_on: [T-5947]
source: user
created: 2026-11-22T19:40:39Z
updated: 2026-12-03T12:49:05Z
asked: derived
---
# Shorthand that expands: the lead writes terse specs, templates or a cheap model expand them, checked by the same gates
## Raw request
> Shorthand that expands: the lead writes terse specs, templates or a cheap model expand them, checked by the same gates
## Interpretation
user 2026-11-22: 'and maybe instead of having to output/intake all of this text constantly, custom scripts or whatever, you able to specify things that expand out, for anything, with very little token usage/context, while not decreasing quality but actually increasing it, and maybe have smaller cheaper models like haiku expand on your stuff since their output/input tokens are cheaper? again without decreasing anything, etc. improving in all areas on top of it' and 'and maybe thats what we can train the local sampo classification model or improve it as well to help with that, etc.' Measured this session: the lead hand-writes every builder round message, delta re-review request, plan section and audit line (a plan script of about 4k output tokens; 200-word messages per round; three audit commands per lane re-typing what the reviewer already wrote, since fm-reviewer has no Bash); lead output is the dearest token. Grounded: steer.expand (T-2625) already expands a user's raw steer with a model and an exam; callcards._expand fills patterns; sampo big expand splits big tasks; the plan gate (core ~6509) checks a plan's shape. Reading 1 (chosen): three tiers of expansion, cheapest first: (a) zero-token templates for whatever state already holds (a round message from the last review's findings and the lane tip, a delta re-review request, accept-with-audits from the reviewer's lens sections), (b) a cheap model (haiku or local) expands a terse spec into a gate-checked plan or brief, the lead reading back only a short summary, (c) the local Sampo model learns from the accepted pairs. Quality rises because the templates carry the full checklist every time and the gates check every expansion. Reading 2: only shorter writing by the lead; ruled out because it drops detail the builders need.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the parts land (lane round/delta/accept templates, audits from a review, spec-to-plan expander, the pair log for the local model) and over 24 h the lead's output tokens per landed lane fall at least 50% from the T-5950 baseline with review findings per lane not rising — verify with `python3 plugin/tests/run.py test_cost -k PerLaneBaseline`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: templates over the review and lane records, steer.expand's expander and exam reused for spec→plan with the plan gate as the checker, the local model trained on the ledger's accepted pairs. fails if: an expansion adds a wrong detail the lead never reads (the gate and a one-screen summary catch shape; a sampled diff review catches content). 2) Haiku for everything. fails if: deterministic texts cost tokens for nothing. 3) Templates only. fails if: plans and briefs still hand-written. 4) Train the local model first. fails if: no data until the pairs exist. 5) Do less: shorter messages. fails if: detail lost. Choice 1 (80%): templates now (zero tokens), the expander next, training when pairs accumulate.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] parts: the children below; then measure with T-5950 against its baseline  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T19:40:39Z created
- 2026-12-03T12:49:05Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
