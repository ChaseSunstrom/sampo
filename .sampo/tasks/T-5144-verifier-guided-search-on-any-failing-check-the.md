---
id: T-5144
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/vsearch.py, plugin/lib/sampo/smith.py, plugin/tests/test_vsearch_trigger.py]
depends_on: [T-5141, T-3010, T-4313]
source: user
created: 2026-11-19T06:10:55Z
updated: 2026-11-26T01:51:12Z
parent: T-4316
big_key: h7
big_sig: 34aa7336
harness_plan: big
batched_in: T-6778
---
# Verifier-guided search on any failing check, the default only when measured
## Raw request
> Child h7 of T-4316 (Hands): Verifier-guided search on any failing check, the default only when measured
## Interpretation
T-4316's Design, the interfaces this child touches:
- note: done (relied on): card format, confined runner, sampo card list/show/call/test/rank and seed cards (T-3160; plugin/lib/sampo/callcards.py:1259 call, :1702 run_tests); harness-driven cards and the off/on paired card bench (T-3181; callcards.py:1457 ARMS, :1603 bench); the exact sign test (callcards.py:1447 sign_test); model and chain cards (T-4837); call outcomes rank pick (T-4919; callcards.py:1687); card requests mined (T-4920; plugin/lib/sampo/cardmine.py); panel cards (T-3662); Sampo Code card tool (smith.py:4211) and skill tool (smith.py:3838, T-1390) with skill use measured and routed (T-3858); skills by name over MCP (mcp.py:76 lib_show takes plugin:skill); profile purposes and for_purpose (T-3744; models.py:313, :665); the frontier gap and its Claude reference arm on held-out exam scenarios (T-3930; louhi.py:4334, gap_ref :4385, sampo exam gap --ref --sonnet).
- note: in flight (relied on, never re-planned): T-4838 card author and grow (its lane rewrites callcards.py and cli.py; its parts T-4919 and T-4920 are merged); T-3486 re-measure gate (callcards.py); T-3010 verifier-guided search (vsearch.py, and a heavy rewrite of smith.py and louhi.py); T-4313 children edit smith.py; T-4314 the yardstick (yardstick.py, yardrun.py, cli.py, measure.py; slices T-5006 and T-5009); T-5005 sampo measure (measure.py, cli.py); T-3923 macros reach Sampo Code and sampo mcp (mcp.py, hooks.py, smith.py); T-3311 art cards with slices T-4994 (artfill.py) and T-4995 (artkit.py, art-abstract, art-landscape, test_art_card_pair), its live A/B, eight more cards and night growth stay T-3311 steps 3 to 5; T-4996 and T-4997 SVG technique cards and the local arm gate (T-3112); T-3855 category skills routing; T-4915 small-model brief skill.
- decision: smith.py is touched by h4 then h7; callcards.py by h6, h8, h10 and h10b in that order; test_purpose_named.py by h3 then h4; test_modelcard.py by h2 then h2b; test_card_render.py by h8 then h8b; test_cardgap.py and cli.py by h10 then h10b; so no two children in a wave share a file
## Assumptions (confidence)
## Acceptance criteria
- [ ] with a fake model the search fires on a failing check of a step that has no verify of its own and once half the turn budget passes with no green check; search auto is the local default only when stub paired exam rows show search beating search 1 at p below 0.05 by callcards.sign_test, else it stays off and the run says why — verify with `python3 plugin/tests/run.py test_vsearch_trigger`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test first with a fake model and stub rows  <- CURRENT
2. [ ] vsearch.should_search and default_on, and the two trigger points in smith
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:55Z created
- 2026-11-19T06:18:36Z set depends_on=['T-5141', 'T-3010', 'T-4313']
- 2026-11-26T01:51:12Z batched into T-6778
## Follow-ups captured
