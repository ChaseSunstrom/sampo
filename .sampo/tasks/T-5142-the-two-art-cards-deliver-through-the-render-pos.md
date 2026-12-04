---
id: T-5142
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/cards/_lib/artkit.py, plugin/cards/art-abstract/card.json, plugin/cards/art-landscape/card.json, plugin/tests/test_card_render.py, plugin/tests/test_art_card_pair.py]
depends_on: [T-5140, T-4995, T-4994]
source: user
created: 2026-11-19T06:10:55Z
updated: 2026-11-26T01:51:12Z
parent: T-4316
big_key: h8b
big_sig: 2b4c73f9
harness_plan: big
batched_in: T-6777
---
# The two art cards deliver through the render post-check
## Raw request
> Child h8b of T-4316 (Hands): The two art cards deliver through the render post-check
## Interpretation
T-4316's Design, the interfaces this child touches:
- note: in flight (relied on, never re-planned): T-4838 card author and grow (its lane rewrites callcards.py and cli.py; its parts T-4919 and T-4920 are merged); T-3486 re-measure gate (callcards.py); T-3010 verifier-guided search (vsearch.py, and a heavy rewrite of smith.py and louhi.py); T-4313 children edit smith.py; T-4314 the yardstick (yardstick.py, yardrun.py, cli.py, measure.py; slices T-5006 and T-5009); T-5005 sampo measure (measure.py, cli.py); T-3923 macros reach Sampo Code and sampo mcp (mcp.py, hooks.py, smith.py); T-3311 art cards with slices T-4994 (artfill.py) and T-4995 (artkit.py, art-abstract, art-landscape, test_art_card_pair), its live A/B, eight more cards and night growth stay T-3311 steps 3 to 5; T-4996 and T-4997 SVG technique cards and the local arm gate (T-3112); T-3855 category skills routing; T-4915 small-model brief skill.
- interface: card.json may carry kinds, the yardstick task kinds a card serves, each suite:kind (exam:bug, exam:vuln, exam:none, cases:TYPE); cardgap.carded_kinds(root) is their union over loaded cards, plugin and admitted store
- interface: card.json post: works asks the parent, after the confined checker passed the source gates, to render the scratch SVGs dark and light through works outside the jail and apply the gates before any byte is written (cardrender.post_check); no browser is status environment, never applied
- decision: smith.py is touched by h4 then h7; callcards.py by h6, h8, h10 and h10b in that order; test_purpose_named.py by h3 then h4; test_modelcard.py by h2 then h2b; test_card_render.py by h8 then h8b; test_cardgap.py and cli.py by h10 then h10b; so no two children in a wave share a file
## Assumptions (confidence)
## Acceptance criteria
- [ ] art-abstract and art-landscape declare post works; in the jail artkit passes the source gates and leaves the render to the parent; a stub-rendered call of each is applied only after its dark and light renders pass the gates, and the pair's own tests still pass — verify with `python3 plugin/tests/run.py test_card_render test_art_card_pair`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test first with a stub renderer over both cards  <- CURRENT
2. [ ] artkit's jailed check passes the source gates when post works is declared; post works in the two card.json files
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:55Z created
- 2026-11-19T06:18:36Z set depends_on=['T-5140', 'T-4995', 'T-4994']
- 2026-11-26T01:51:12Z batched into T-6777
## Follow-ups captured
