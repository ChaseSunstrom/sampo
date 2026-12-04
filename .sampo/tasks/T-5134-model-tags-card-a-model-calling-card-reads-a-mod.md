---
id: T-5134
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/cards/model-tags/card.json, plugin/cards/model-tags/prompt.txt, plugin/cards/model-tags/check.py, plugin/cards/model-tags/tests.json, plugin/tests/fixtures/model_cards, plugin/tests/test_modelcard.py]
depends_on: [T-5131]
source: user
created: 2026-11-19T06:10:54Z
updated: 2026-11-26T01:50:14Z
parent: T-4316
big_key: h2
big_sig: d673d1d2
harness_plan: big
batched_in: T-6666
---
# Model-tags card: a model calling card reads a model card into purposes, sampling and avoid
## Raw request
> Child h2 of T-4316 (Hands): Model-tags card: a model calling card reads a model card into purposes, sampling and avoid
## Interpretation
T-4316's Design, the interfaces this child touches:
- interface: card.json may carry kinds, the yardstick task kinds a card serves, each suite:kind (exam:bug, exam:vuln, exam:none, cases:TYPE); cardgap.carded_kinds(root) is their union over loaded cards, plugin and admitted store
- interface: card.json post: works asks the parent, after the confined checker passed the source gates, to render the scratch SVGs dark and light through works outside the jail and apply the gates before any byte is written (cardrender.post_check); no browser is status environment, never applied
- decision: smith.py is touched by h4 then h7; callcards.py by h6, h8, h10 and h10b in that order; test_purpose_named.py by h3 then h4; test_modelcard.py by h2 then h2b; test_card_render.py by h8 then h8b; test_cardgap.py and cli.py by h10 then h10b; so no two children in a wave share a file
## Assumptions (confidence)
## Acceptance criteria
- [ ] with a stub model the model-tags card turns each fixture model card into purposes, body and avoid that pass its schema and checker, and an unknown purpose is refused — verify with `python3 plugin/tests/run.py test_modelcard`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test first with a stub model and two fixture model cards  <- CURRENT
2. [ ] the card folder (kind model, output schema over models.PURPOSES, tests.json with a refused case)
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:54Z created
- 2026-11-26T01:50:14Z batched into T-6666
## Follow-ups captured
- [ ] FEATURE: callcards: a trusted post-check render for art cards: Sampo runs works' _render_all on a card's created files outside the jail, so art-abstract and art-landscape calls can pass (their two tests.json environment cases flip to pass). From T-… (f-50e351e7 discovered) — whole text: audits/T-5134.finding-50e351e7.md
