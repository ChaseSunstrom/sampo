---
id: T-5137
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/modelcard.py, plugin/lib/sampo/modelup.py, plugin/tests/test_modelcard.py]
depends_on: [T-5134]
source: user
created: 2026-11-19T06:10:55Z
updated: 2026-11-26T01:50:14Z
parent: T-4316
big_key: h2b
big_sig: 19ed45ca
harness_plan: big
batched_in: T-6666
---
# Tagging a profile: sampo models tag writes a model card's purposes, sampling and avoid into that profile
## Raw request
> Child h2b of T-4316 (Hands): Tagging a profile: sampo models tag writes a model card's purposes, sampling and avoid into that profile
## Interpretation
T-4316's Design, the interfaces this child touches:
- decision: smith.py is touched by h4 then h7; callcards.py by h6, h8, h10 and h10b in that order; test_purpose_named.py by h3 then h4; test_modelcard.py by h2 then h2b; test_card_render.py by h8 then h8b; test_cardgap.py and cli.py by h10 then h10b; so no two children in a wave share a file
## Assumptions (confidence)
## Acceptance criteria
- [ ] with a stub model, sampo models tag NAME FILE writes purposes, body and avoid into that profile of a temp models.json so models.route reads them, keeps the profile's other keys and refuses an unknown profile; sampo models tag with no NAME lists each configured profile with its purposes and avoid and exits 1 when a local one has none — verify with `python3 plugin/tests/run.py test_modelcard`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test first over a temp models.json  <- CURRENT
2. [ ] modelcard.tags and apply, the tag words in modelup.cmd_models and its usage and typo lines
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:55Z created
- 2026-11-26T01:50:14Z batched into T-6666
## Follow-ups captured
