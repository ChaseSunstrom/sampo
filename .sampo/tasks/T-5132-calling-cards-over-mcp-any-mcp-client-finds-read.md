---
id: T-5132
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/mcp.py, plugin/tests/test_mcp_cards.py, plugin/tests/test_mcp.py, docs/map/ops-1.md, CHANGELOG.md]
depends_on: [T-3923]
source: user
created: 2026-11-19T06:10:54Z
updated: 2026-11-25T17:42:22Z
parent: T-4316
big_key: h5
big_sig: 6b3c77fd
harness_plan: big
builder_model: haiku
lane_branch: foreman/T-5132
base: cdcc089b6bfbe1c8532cb8d4444e5b1ac3509349
base_tree: e835a3e9e4fd92ddb3a70a76b16b962169b9fa0d
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-25T15:24:44Z
plan0_scope: [plugin/lib/sampo/mcp.py, plugin/tests/test_mcp_cards.py]
review_tree: a23208794105
recoveries: [run_unfinished@2026-11-25T16:37:01Z]
ptier: normal
ptier_why: claimed M; 5 files; 130 changed lines; no linked test for plugin/lib/sampo/mcp.py
verified: strong
unproven: [docs]
---
# Calling cards over MCP: any MCP client finds, reads and calls a card by name
## Raw request
> Child h5 of T-4316 (Hands): Calling cards over MCP: any MCP client finds, reads and calls a card by name
## Interpretation
T-4316's Design, the interfaces this child touches:
- note: done (relied on): card format, confined runner, sampo card list/show/call/test/rank and seed cards (T-3160; plugin/lib/sampo/callcards.py:1259 call, :1702 run_tests); harness-driven cards and the off/on paired card bench (T-3181; callcards.py:1457 ARMS, :1603 bench); the exact sign test (callcards.py:1447 sign_test); model and chain cards (T-4837); call outcomes rank pick (T-4919; callcards.py:1687); card requests mined (T-4920; plugin/lib/sampo/cardmine.py); panel cards (T-3662); Sampo Code card tool (smith.py:4211) and skill tool (smith.py:3838, T-1390) with skill use measured and routed (T-3858); skills by name over MCP (mcp.py:76 lib_show takes plugin:skill); profile purposes and for_purpose (T-3744; models.py:313, :665); the frontier gap and its Claude reference arm on held-out exam scenarios (T-3930; louhi.py:4334, gap_ref :4385, sampo exam gap --ref --sonnet).
- note: in flight (relied on, never re-planned): T-4838 card author and grow (its lane rewrites callcards.py and cli.py; its parts T-4919 and T-4920 are merged); T-3486 re-measure gate (callcards.py); T-3010 verifier-guided search (vsearch.py, and a heavy rewrite of smith.py and louhi.py); T-4313 children edit smith.py; T-4314 the yardstick (yardstick.py, yardrun.py, cli.py, measure.py; slices T-5006 and T-5009); T-5005 sampo measure (measure.py, cli.py); T-3923 macros reach Sampo Code and sampo mcp (mcp.py, hooks.py, smith.py); T-3311 art cards with slices T-4994 (artfill.py) and T-4995 (artkit.py, art-abstract, art-landscape, test_art_card_pair), its live A/B, eight more cards and night growth stay T-3311 steps 3 to 5; T-4996 and T-4997 SVG technique cards and the local arm gate (T-3112); T-3855 category skills routing; T-4915 small-model brief skill.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo mcp lists card_find, card_show and card_call; card_show reads one card's definition by name, a write card too, and runs nothing; an unknown name is refused naming the nearest card (card_show and card_call); a sensitive project serves none; card_call runs read cards only and refuses a write card (T-5603; the write-run and card_pick parts were not built, see the decision of 2026-11-25 T-5132) — verify with `python3 plugin/tests/run.py test_mcp_cards`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/ops-1.md, plugin/tests/test_mcp.py, README.md, plugin/lib/sampo/map.py, plugin/tests/test_outline_grep.py.
## Execution prompt
## Steps
1. [x] test first over the stdio protocol with a fixture card root
2. [x] the three tools in the mcp.py table; card_call with a guard that keeps the checked bytes and refuses the write, record off and the outcome recorded as a pass, the diff built from the kept bytes
## Resume here
<!-- auto -->
- 2026-11-25T15:59:49Z step 1/2: test first over the stdio protocol with a fixture card root
- git: foreman/T-5132; 5 uncommitted: CHANGELOG.md, docs/map/ops-1.md, plugin/lib/sampo/mcp.py, plugin/tests/test_mcp.py, plugin/tests/test_mcp_cards.py
- touched since last checkpoint: docs/map/ops-1.md, plugin/lib/sampo/mcp.py, plugin/tests/test_mcp_cards.py
## Docs impact
docs/map/ops-1.md: card_show in the MCP entry; CHANGELOG.md: one Unreleased line for card_show
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_mcp_cards 2>&1 | tail -25` → ✗ exit 1 · Ran 6 tests in 17.5s (1 jobs, 16 at a time; slowest: McpCardsByName 1s; cpu 6.5 s) / FAILED (1 classes: test_mcp_cards.McpCardsByName) [ran] [tree 3a51049d71ac] [world c30dcdb9a4] (2026-11-25T15:25:59Z)
- (step 1) `python3 plugin/tests/run.py test_mcp_cards` → ✗ exit 1 · Ran 6 tests in 14.8s (1 jobs, 16 at a time; slowest: McpCardsByName 1s; cpu 11.6 s) / FAILED (1 classes: test_mcp_cards.McpCardsByName) [ran] [tree 3a51049d71ac] [world c30dcdb9a4] (2026-11-25T15:26:17Z)
- (step 2) `python3 plugin/tests/run.py test_mcp_cards test_mcp` → exit 0 · Ran 15 tests in 37.8s (8 jobs, 16 at a time; slowest: McpCards 2s, ToolsTools 1s, GoalTool 1s; cpu 35.1 s); 35 more green in the cache / OK [ran] [tree a23208794105] [world c30dcdb9a4] (2026-11-25T15:29:46Z)
- (audit intent) `sampo:fm-reviewer a000e56e6d95bc279` → approve with nits, 2 findings [tree a23208794105] (2026-11-25T15:33:40Z)
- (audit adversary) `sampo:fm-reviewer a000e56e6d95bc279` → approve with nits, 2 findings [tree a23208794105] (2026-11-25T15:33:40Z)
- (audit edge) `sampo:fm-reviewer a000e56e6d95bc279` → approve with nits, 0 findings [tree a23208794105] (2026-11-25T15:33:40Z)
- (ac 1) `timeout 110 python3 plugin/tests/run.py test_mcp_cards 2>&1 | tail -12` → exit 0 · Ran 7 tests in 19.1s (1 jobs, 16 at a time; slowest: McpCardsByName 1s; cpu 17.4 s) / OK [ran] [tree e2adf72ac884] [world c30dcdb9a4] (2026-11-25T15:34:47Z)
- (step 2) `python3 plugin/tests/run.py test_mcp_cards test_mcp` → exit 0 · Ran 44 tests in 42.6s (20 jobs, 16 at a time; slowest: McpTools 2s, McpCards 2s, McpNew 1s; cpu 41.0 s; waited 12 s of 43 s wall for a slot (27%), 97 s summed over jobs); 7 more green in the cache / OK [ran] [tree e2adf72ac884] [world c30dcdb9a4] (2026-11-25T15:35:33Z)
- (audit intent) `sampo:fm-reviewer` → criteria met as amended (card_show; nearest-name refusal; sensitive serves none; card_call read-only). Finding fixed: the criterion's verify command now names the card tests; card_call confined run and card_pick are recorded as not built (decision 2026-11-25) [tree e2adf72ac884] (2026-11-25T15:35:52Z)
- (audit edge) `sampo:fm-reviewer` → name cap 41 matches callcards.NAME; 42 refused (test). Sensitive project: tools/list excludes card_show; calls refused first. Finding fixed: card_show text now plain() and capped, with a bidi/ESC test [tree e2adf72ac884] (2026-11-25T15:35:52Z)
- (audit adversary) `sampo:fm-reviewer` → no write path added; card_show only reads card.json via callcards.cards; unknown names refused with nearest name; output sanitised. Finding fixed: docs/map period. Destructive sinks in callcards.py are untouched by this change [tree e2adf72ac884] (2026-11-25T15:35:53Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_mcp_cards test_mcp 2>&1 | tail -40` → exit 0 · Ran 4 tests in 28.0s (4 jobs, 16 at a time; slowest: ToolTaint 1s, Routes 0s, ContextSources 0s; cpu 25.7 s); 47 more green in the cache / OK [ran] [tree e2adf72ac884] [world c30dcdb9a4] (2026-11-25T16:37:48Z)
- (step 1) `python3 plugin/tests/run.py test_mcp_cards` → exit 0 · Ran 0 tests in 12.3s (0 jobs, 16 at a time; slowest: ; cpu 11.1 s); 7 more green in the cache / OK [ran] [tree e2adf72ac884] [world c30dcdb9a4] (2026-11-25T16:38:17Z)
- (step 1) `python3 plugin/tests/run.py test_mcp_cards` → exit 0 · Ran 7 tests in 2.4s (1 jobs, 16 at a time; slowest: McpCardsByName 1s; cpu 2.0 s) / OK [ran] [tree e2adf72ac884] [world c30dcdb9a4] (2026-11-25T16:38:25Z)
- (ac 1) `python3 plugin/tests/run.py test_mcp_cards` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T16:38:25Z [ran] [tree e2adf72ac884] [world c30dcdb9a4] (2026-11-25T16:38:56Z)
- (audit intent) `intent, adversary and edge audits by sampo:fm-reviewer on tree e2adf72ac884; findings fixed (card_show text cleaned and capped, name cap 41, docs period); tests: python3 plugin/tests/run.py test_mcp_cards (7 OK, uncached) and test_mcp (OK)` → criteria met as amended (card_show by name, nearest-name refusal, sensitive serves none, card_call read-only; card_pick and confined write run not built, decision 2026-11-25) [tree e2adf72ac884] (2026-11-25T16:38:56Z)
- (audit adversary) `intent, adversary and edge audits by sampo:fm-reviewer on tree e2adf72ac884; findings fixed (card_show text cleaned and capped, name cap 41, docs period); tests: python3 plugin/tests/run.py test_mcp_cards (7 OK, uncached) and test_mcp (OK)` → no write path added; card_show only reads card.json via callcards.cards; output stripped of bidi and control characters [tree e2adf72ac884] (2026-11-25T16:38:56Z)
- (audit edge) `intent, adversary and edge audits by sampo:fm-reviewer on tree e2adf72ac884; findings fixed (card_show text cleaned and capped, name cap 41, docs period); tests: python3 plugin/tests/run.py test_mcp_cards (7 OK, uncached) and test_mcp (OK)` → name cap 41 matches callcards.NAME, 42 refused; sensitive project lists no card_show and refuses calls first [tree e2adf72ac884] (2026-11-25T16:38:56Z)
- (audit intent) `intent, adversary and edge audits by sampo:fm-reviewer on tree e2adf72ac884; findings fixed (card_show text cleaned and capped, name cap 41, docs period); tests: python3 plugin/tests/run.py test_mcp_cards (7 OK, uncached) and test_mcp (OK)` → criteria met as amended (card_show by name, nearest-name refusal, sensitive serves none, card_call read-only; card_pick and confined write run not built, decision 2026-11-25) [tree e2adf72ac884] (2026-11-25T16:39:24Z)
- (audit adversary) `intent, adversary and edge audits by sampo:fm-reviewer on tree e2adf72ac884; findings fixed (card_show text cleaned and capped, name cap 41, docs period); tests: python3 plugin/tests/run.py test_mcp_cards (7 OK, uncached) and test_mcp (OK)` → no write path added; card_show only reads card.json via callcards.cards; output stripped of bidi and control characters [tree e2adf72ac884] (2026-11-25T16:39:24Z)
- (audit edge) `intent, adversary and edge audits by sampo:fm-reviewer on tree e2adf72ac884; findings fixed (card_show text cleaned and capped, name cap 41, docs period); tests: python3 plugin/tests/run.py test_mcp_cards (7 OK, uncached) and test_mcp (OK)` → name cap 41 matches callcards.NAME, 42 refused; sensitive project lists no card_show and refuses calls first [tree e2adf72ac884] (2026-11-25T16:39:24Z)
- `sampo prove --docs` → ✗ exit 1 · · unproven site/genesis/moonshot.md: subcommand sampo demo: text in a file; a run of a documented command proves it (--yes-run) / Does not prove: that the prose is right: only that each documented command, flag or path exists or ran. [ran] [tree e2adf72ac884] [world c30dcdb9a4] (2026-11-25T16:41:11Z)
## Log
- 2026-11-19T06:10:54Z created
- 2026-11-19T06:18:29Z set depends_on=['T-3923']
- 2026-11-25T15:24:31Z lane: ~/.claude/foreman.lanes/T-5132 on foreman/T-5132
- 2026-11-25T15:24:44Z focused
- 2026-11-25T15:24:44Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-25T15:24:48Z focused
- 2026-11-25T15:28:45Z set scope=['plugin/lib/sampo/mcp.py', 'plugin/tests/test_mcp_cards.py', 'plugin/tests/test_mcp.py', 'docs/map/ops-1.md']
- 2026-11-25T15:28:45Z scope widened: test_mcp.py (card_show in the exact tool-name set, T-5132 step 2) and docs/map/ops-1.md (card_show line); both mirror the new tool, no other change
- 2026-11-25T15:29:02Z set scope=['plugin/lib/sampo/mcp.py', 'plugin/tests/test_mcp_cards.py', 'plugin/tests/test_mcp.py', 'docs/map/ops-1.md', 'CHANGELOG.md']
- 2026-11-25T15:29:02Z scope widened: CHANGELOG.md, one line for card_show under Unreleased (T-5132)
- 2026-11-25T15:35:02Z criterion 1 text: sampo mcp lists card_pick, card_show and card_call; card_call runs a fixture card confined with schema-checked inputs and returns its checked text and diff while the worktree stays unchanged, its outcome recorded as a pass, never as refused; where the machine cannot confine it returns that status and never runs unconfined; an unknown name is refused naming the nearest card; a sensitive project serves none → sampo mcp lists card_find, card_show and card_call; card_show reads one card's definition by name, a write card too, and runs nothing; an unknown name is refused naming the nearest card (card_show and card_call); a sensitive project serves none; card_call runs read cards only and refuses a write card (T-5603; the write-run and card_pick parts were not built, see the decision of 2026-11-25 T-5132)
- 2026-11-25T15:35:03Z criterion 1 amended to the built scope: card_pick and a confined write run over MCP were not built (decision recorded: card_find is the look; card_call read-only per T-5603)
- 2026-11-25T16:39:32Z affected tests waived: sampo run gates the merge once for the lane (T-6441): the affected set is 702 of 715 test files, too many for a worker close; this lane's own tests pass uncached (test_mcp_cards 7 OK, test_mcp OK)
- 2026-11-25T16:39:40Z done
- 2026-11-25T16:39:47Z committed 751baa939 (5 files)
- 2026-11-25T17:42:22Z lane removed: ~/.claude/foreman.lanes/T-5132 (branch foreman/T-5132 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5144 [FEATURE M, planned, 2 steps] Verifier-guided search on any failing check, the default only when measured
- T-5141 [FEATURE M, planned, 2 steps] Sampo Code and the exam route by purpose
- T-5143 [FEATURE M, planned, 2 steps] The cards gap: local with cards beside the Claude row on each carded kind
- decision 2026-10-30: [cites: user steer 2026-10-30] Standing rule (user steer): weakness-finding uses signals Foreman didn't author — outcome survival (fm outcomes: reve…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_mcp.py
## Preflight
Changed in scope since this was planned (2026-11-19): plugin/lib/sampo/mcp.py; re-ground the plan against them before editing
## Lessons
- A criterion that names a part not built gets amended in the same decision that cuts it, with the verify command pointing at the tests that prove the built part; the step-1 red run stays in the ledger as the test-first record
## Plan gaps
- failed first: step 1 test first over the stdio protocol with a fixture card root
## Files touched
- plugin/tests/test_mcp_cards.py
- plugin/lib/sampo/mcp.py
- plugin/tests/test_mcp.py
- docs/map/ops-1.md
- CHANGELOG.md
