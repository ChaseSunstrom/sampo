---
id: T-5143
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/cardgap.py, plugin/lib/sampo/callcards.py, plugin/lib/sampo/cli.py, plugin/tests/test_cardgap.py]
depends_on: [T-5133, T-5140, T-4314, T-4838, T-3010, T-5125]
source: user
created: 2026-11-19T06:10:55Z
updated: 2026-11-26T01:51:12Z
parent: T-4316
big_key: h10
big_sig: 2676d08c
harness_plan: big
batched_in: T-6777
---
# The cards gap: local with cards beside the Claude row on each carded kind
## Raw request
> Child h10 of T-4316 (Hands): The cards gap: local with cards beside the Claude row on each carded kind
## Interpretation
T-4316's Design, the interfaces this child touches:
- note: done (relied on): card format, confined runner, sampo card list/show/call/test/rank and seed cards (T-3160; plugin/lib/sampo/callcards.py:1259 call, :1702 run_tests); harness-driven cards and the off/on paired card bench (T-3181; callcards.py:1457 ARMS, :1603 bench); the exact sign test (callcards.py:1447 sign_test); model and chain cards (T-4837); call outcomes rank pick (T-4919; callcards.py:1687); card requests mined (T-4920; plugin/lib/sampo/cardmine.py); panel cards (T-3662); Sampo Code card tool (smith.py:4211) and skill tool (smith.py:3838, T-1390) with skill use measured and routed (T-3858); skills by name over MCP (mcp.py:76 lib_show takes plugin:skill); profile purposes and for_purpose (T-3744; models.py:313, :665); the frontier gap and its Claude reference arm on held-out exam scenarios (T-3930; louhi.py:4334, gap_ref :4385, sampo exam gap --ref --sonnet).
- note: in flight (relied on, never re-planned): T-4838 card author and grow (its lane rewrites callcards.py and cli.py; its parts T-4919 and T-4920 are merged); T-3486 re-measure gate (callcards.py); T-3010 verifier-guided search (vsearch.py, and a heavy rewrite of smith.py and louhi.py); T-4313 children edit smith.py; T-4314 the yardstick (yardstick.py, yardrun.py, cli.py, measure.py; slices T-5006 and T-5009); T-5005 sampo measure (measure.py, cli.py); T-3923 macros reach Sampo Code and sampo mcp (mcp.py, hooks.py, smith.py); T-3311 art cards with slices T-4994 (artfill.py) and T-4995 (artkit.py, art-abstract, art-landscape, test_art_card_pair), its live A/B, eight more cards and night growth stay T-3311 steps 3 to 5; T-4996 and T-4997 SVG technique cards and the local arm gate (T-3112); T-3855 category skills routing; T-4915 small-model brief skill.
- decision: smith.py is touched by h4 then h7; callcards.py by h6, h8, h10 and h10b in that order; test_purpose_named.py by h3 then h4; test_modelcard.py by h2 then h2b; test_card_render.py by h8 then h8b; test_cardgap.py and cli.py by h10 then h10b; so no two children in a wave share a file
## Assumptions (confidence)
## Acceptance criteria
- [ ] from stub card-bench rows, yardstick rows and exam reference lines, gap pairs by suite, project and scenario through yardstick.gap with paired on and reports per carded kind the cards rate beside the Claude rate with n; a Haiku reference line sits on neither side; sampo card gap exits 1 when a kind trails or has under MIN_N pairs and 0 when every carded kind matches — verify with `python3 plugin/tests/run.py test_cardgap`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test first with fixture rows  <- CURRENT
2. [ ] cardgap.rows and gap, and the gap action in callcards.cmd_card and cli.py
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:55Z created
- 2026-11-19T06:18:36Z set depends_on=['T-5133', 'T-5140', 'T-4314', 'T-4838', 'T-3010', 'T-5125']
- 2026-11-26T01:51:12Z batched into T-6777
## Follow-ups captured
