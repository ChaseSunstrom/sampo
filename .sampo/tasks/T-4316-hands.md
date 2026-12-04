---
id: T-4316
type: FEATURE
tier: HUGE
status: planned
priority: normal
scope: []
depends_on: [T-4313, T-4314, T-5131, T-5132, T-5133, T-5134, T-5135, T-5136, T-5137, T-5138, T-5139, T-5140, T-5141, T-5142, T-5143, T-5144, T-5145, T-5146]
source: user
created: 2026-11-11T16:55:58Z
updated: 2026-11-26T01:50:47Z
parent: T-4233
big_branch: big/T-4316
big_cut: fdf50b3b0d21fdb1db6d19c8e42cf4a5f22654ba
batched_in: T-6730
---
# Hands
## Raw request
> Milestone m4 of T-4233 (PROGRAMME 2 Local minds: small local models finish real tasks alone (the AI architecture)): Hands. Outcome: verified calling cards and skills any model calls by name, purpose routing per model card, verifier-guided search, art cards; a small model with the cards matches the yardstick's Claude row on the carded task kinds
## Interpretation
verified calling cards and skills any model calls by name, purpose routing per model card, verifier-guided search, art cards; a small model with the cards matches the yardstick's Claude row on the carded task kinds
This milestone is part of T-4233's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4316.
## Assumptions (confidence)
## Acceptance criteria
- [ ] verified calling cards and skills any model calls by name, purpose routing per model card, verifier-guided search, art cards; a small model with the cards matches the yardstick's Claude row on the carded task kinds
- [ ] a calling card is verified twice: its own tests in the confined runner, and a second writer's generator agreeing with it on its cases and schema-generated inputs; a disagreement holds the card provisional, offered after proven cards — verify with `python3 plugin/tests/run.py test_carddiff`
- [ ] any model calls cards and skills by name: Sampo Code's card and skill tools, sampo card call, and the MCP tools card_pick, card_show and card_call — verify with `python3 plugin/tests/run.py test_mcp_cards`
- [ ] every model job names its purpose and goes only to a model whose card lists that job and does not warn against it, best exam score first; profiles get purposes, sampling and warnings from the model-tags card — verify with `python3 plugin/tests/run.py test_purpose_route test_modelcard test_purpose_named test_smith_purpose`
- [ ] verifier-guided search fires on any step's failing check and at half the turn budget with no green check, and is the local default only when its paired exam rows beat search 1 — verify with `python3 plugin/tests/run.py test_vsearch_trigger`
- [ ] art cards deliver: their SVGs are rendered dark and light and gated by works outside the jail before any byte is written — verify with `python3 plugin/tests/run.py test_card_render`
- [ ] sampo card gap shows, per carded task kind, the local-with-cards pass rate beside the yardstick's Claude row and exits 1 when one trails or is unmeasured — verify with `python3 plugin/tests/run.py test_cardgap test_card_kinds`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4316, then sampo big check T-4316  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:55:58Z created
- 2026-11-19T05:04:54Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:10:55Z big expand: h1=T-5131, h5=T-5132, h9=T-5133, h2=T-5134, h3=T-5135, h6=T-5136, h2b=T-5137, h3b=T-5138, h3c=T-5139, h8=T-5140, h4=T-5141, h8b=T-5142, h10=T-5143, h7=T-5144, h10b=T-5145, h11=T-5146
- 2026-11-19T06:22:36Z expanded by the milestone planner workflow: h1=T-5131 h5=T-5132 h9=T-5133 h2=T-5134 h3=T-5135 h6=T-5136 h2b=T-5137 h3b=T-5138 h3c=T-5139 h8=T-5140 h4=T-5141 h8b=T-5142 h10=T-5143 h7=T-5144 h10b=T-5145 h11=T-5146; cross-milestone file clashes ordered T-4336 first (owns the measure registry), then by milestone number
- 2026-11-26T01:50:47Z batched into T-6730
## Follow-ups captured
## Design
note: Hands is done when any model, local or Claude, calls verified calling cards and skills by name; each model job names its purpose and goes only to models whose own card says they are built for it; verifier-guided search runs on any failing check; art cards render and pass the works gates; and on every task kind that has cards, a small local model using them passes as often as the Claude row of the yardstick.
note: done (relied on): card format, confined runner, sampo card list/show/call/test/rank and seed cards (T-3160; plugin/lib/sampo/callcards.py:1259 call, :1702 run_tests); harness-driven cards and the off/on paired card bench (T-3181; callcards.py:1457 ARMS, :1603 bench); the exact sign test (callcards.py:1447 sign_test); model and chain cards (T-4837); call outcomes rank pick (T-4919; callcards.py:1687); card requests mined (T-4920; plugin/lib/sampo/cardmine.py); panel cards (T-3662); Sampo Code card tool (smith.py:4211) and skill tool (smith.py:3838, T-1390) with skill use measured and routed (T-3858); skills by name over MCP (mcp.py:76 lib_show takes plugin:skill); profile purposes and for_purpose (T-3744; models.py:313, :665); the frontier gap and its Claude reference arm on held-out exam scenarios (T-3930; louhi.py:4334, gap_ref :4385, sampo exam gap --ref --sonnet).
note: in flight (relied on, never re-planned): T-4838 card author and grow (its lane rewrites callcards.py and cli.py; its parts T-4919 and T-4920 are merged); T-3486 re-measure gate (callcards.py); T-3010 verifier-guided search (vsearch.py, and a heavy rewrite of smith.py and louhi.py); T-4313 children edit smith.py; T-4314 the yardstick (yardstick.py, yardrun.py, cli.py, measure.py; slices T-5006 and T-5009); T-5005 sampo measure (measure.py, cli.py); T-3923 macros reach Sampo Code and sampo mcp (mcp.py, hooks.py, smith.py); T-3311 art cards with slices T-4994 (artfill.py) and T-4995 (artkit.py, art-abstract, art-landscape, test_art_card_pair), its live A/B, eight more cards and night growth stay T-3311 steps 3 to 5; T-4996 and T-4997 SVG technique cards and the local arm gate (T-3112); T-3855 category skills routing; T-4915 small-model brief skill.
note: T-4860 (escalate errors pass through) is already merged into the trunk (commit 26b417974) though its task still reads planned, so no child waits on it.
note: captured items this plan supersedes, to close as duplicates when the child lands: T-3750 by h1 to h4, T-4926 by h6, T-4877 by h7. They hold a raw request only, no plan or lane.
note: T-4995 left the trusted render outside the jail as a follow-up (its andon answer of 2026-11-19); h8 and h8b are that follow-up and no other task holds it.
interface: a model profile in models.json may carry purposes (jobs from models.PURPOSES: code, agent, tools, structured, reasoning, text, 3d-scenes, embeddings, vision, long-context), body (sampling from its card) and avoid (jobs its card warns against); models._profile validates all three
interface: models.route(purpose, profiles=None, scores=None) returns the profiles that list the purpose, else those declaring none, never a specialist that does not list it, minus any whose avoid names the purpose (fallback included); then by held-out exam share per profile, ties in configured order; an empty list when none is left, and resolve(purpose=) then says which job no model serves; scores default to the newest held-out share per profile read straight from the project research/gap.jsonl, with no louhi import on the routing path
interface: models.complete(..., purpose=None) hands the purpose to note_call as its kind, so the call ledger names each call job
interface: moonscale's shared local picker (_generative, _locals, _local) and _ask take purpose and pick through models.route; ahead, foresight, hooks, ideas, kalevala, night, regen, selfaware, steermeter and the card author reach local models through it, so a caller names its job there and _ask names it on its complete call (text when left out)
interface: modelcard.tags(card_text) runs the model-tags calling card (kind model; output schema purposes, body, avoid) and modelcard.apply(name, tags) writes them into that profile; sampo models tag NAME FILE is the caller, and sampo models tag with no NAME lists each configured profile with its purposes and avoid and exits 1 when a local one has none
interface: card.json may carry kinds, the yardstick task kinds a card serves, each suite:kind (exam:bug, exam:vuln, exam:none, cases:TYPE); cardgap.carded_kinds(root) is their union over loaded cards, plugin and admitted store
interface: cardgap.rows(p) gives yardstick rows (suite, project, run, id, kind, arm, harness, model, passed): local rows from the card bench with arm on as arm local and harness cards; Claude rows from yardstick.rows() and from louhi graded held-out exam lines as suite exam, each classified by the yardstick's own arm rule, so a Haiku reference line is smoke and sits on neither side
interface: cardgap.gap(rows, kinds) is yardstick.gap with paired on over the Claude rows and the cards rows alone (plain local rows left out), cut to the carded kinds: never a second gap formula
interface: sampo card gap [--json] prints the per carded kind table and exits 1 when a carded kind trails Claude or has fewer than MIN_N paired scenarios; the measure cards-gap in measure.py reads the same number
interface: MCP tools card_pick (text, k), card_show (name) and card_call (name, inputs) wrap callcards.pick, cards and call; card_call proposes: the card runs confined and checked, a guard keeps the checked bytes and refuses the write, the call goes with record off and its outcome is recorded as a pass (a proposal never counts as refused against the card's rank), and the tool returns callcards.text plus the diff for the client to apply; sampo mcp never writes the worktree, and a card_pick miss files a card request as pick does
interface: card.json post: works asks the parent, after the confined checker passed the source gates, to render the scratch SVGs dark and light through works outside the jail and apply the gates before any byte is written (cardrender.post_check); no browser is status environment, never applied
decision: verified means run_tests passes and an independent second writer gen.py agrees with the card on its cases plus schema-generated inputs; a disagreement holds the card provisional (carddiff.py), offered after proven cards until a reference input settles it
decision: verifier-guided search fires on a failing check of any step and once half the turn budget passes with no green check; search auto becomes the local default only when recorded search rows beat search 1 on paired exam scenarios at sign-test p below 0.05 (callcards.sign_test, no second copy), else it stays off and the run says why
decision: every model call site names its purpose; test_purpose_named scans plugin/lib/sampo with models imported under any name (models, m, sm, smodels) and fails on a complete call without purpose; its allowlist starts with the modules later children convert and h4 empties it; a module that lands later with an unnamed call fails the scan, and its own lane names the purpose
decision: a profile purpose or avoid word outside models.PURPOSES is kept and warned about, never a ModelError, so an existing models.json keeps loading; route refuses a purpose outside PURPOSES, which is a caller bug
decision: a Sampo Code run keeps one acting model: with no model named it acts on route code for the whole run and asks its plan and close notes of route reasoning when no planner is named; it never switches models between turns
decision: the cards arm is measured on the scenarios the Claude reference graded (paired by suite, project and scenario), never on a different set; the reference that counts as Claude is Sonnet or Opus (sampo exam gap --ref --sonnet), never Haiku, as the yardstick rules
decision: no new runner and no model call in any test: card bench rows, yardstick rows and louhi reference lines are the only data; every test uses stub models
decision: smith.py is touched by h4 then h7; callcards.py by h6, h8, h10 and h10b in that order; test_purpose_named.py by h3 then h4; test_modelcard.py by h2 then h2b; test_card_render.py by h8 then h8b; test_cardgap.py and cli.py by h10 then h10b; so no two children in a wave share a file
note: the Integration run: sampo models tag NAME FILE for each local profile from its model card; sampo exam gap --ref --sonnet on the newest held-out exam run a local profile answered; sampo card bench --held on that run with the same local profile; then sampo models tag and sampo card gap
## Breakdown
[h1] Purpose routing: route(purpose) picks only models made for the job, never one whose card warns against it, best exam score first
type: FEATURE
tier: M
files: plugin/lib/sampo/models.py, plugin/tests/test_purpose_route.py
covers: 4
criterion: route keeps the profiles that list the purpose, else those declaring none, never a specialist that does not list it and never one whose avoid names it (fallback included), orders by held-out share read from research/gap.jsonl without importing louhi, and returns none when no profile is left, which resolve(purpose=) reports naming the job; a malformed avoid is refused while an unknown purpose word in a profile only warns; complete records its purpose in the call ledger :: python3 plugin/tests/run.py test_purpose_route
step: test first with stub profiles and stub gap rows
step: PURPOSES and avoid in _profile, route(), resolve(purpose=) and complete(purpose=) into note_call

[h2] Model-tags card: a model calling card reads a model card into purposes, sampling and avoid
type: FEATURE
tier: M
files: plugin/cards/model-tags/card.json, plugin/cards/model-tags/prompt.txt, plugin/cards/model-tags/check.py, plugin/cards/model-tags/tests.json, plugin/tests/fixtures/model_cards, plugin/tests/test_modelcard.py
after: h1
covers: 4
criterion: with a stub model the model-tags card turns each fixture model card into purposes, body and avoid that pass its schema and checker, and an unknown purpose is refused :: python3 plugin/tests/run.py test_modelcard
step: test first with a stub model and two fixture model cards
step: the card folder (kind model, output schema over models.PURPOSES, tests.json with a refused case)

[h2b] Tagging a profile: sampo models tag writes a model card's purposes, sampling and avoid into that profile
type: FEATURE
tier: S
files: plugin/lib/sampo/modelcard.py, plugin/lib/sampo/modelup.py, plugin/tests/test_modelcard.py
after: h2
covers: 4
criterion: with a stub model, sampo models tag NAME FILE writes purposes, body and avoid into that profile of a temp models.json so models.route reads them, keeps the profile's other keys and refuses an unknown profile; sampo models tag with no NAME lists each configured profile with its purposes and avoid and exits 1 when a local one has none :: python3 plugin/tests/run.py test_modelcard
step: test first over a temp models.json
step: modelcard.tags and apply, the tag words in modelup.cmd_models and its usage and typo lines

[h3] The purpose scan, and the shared local picker carries the job
type: FEATURE
tier: M
files: plugin/tests/test_purpose_named.py, plugin/lib/sampo/moonscale.py, plugin/lib/sampo/regen.py, plugin/lib/sampo/foresight.py
after: h1
covers: 4
criterion: an AST scan of plugin/lib/sampo, with models imported under any name, finds no complete call without purpose outside an allowlist of the modules later children convert (ahead, steermeter, playbooks, selfaware, hooks, bench_swe, benchtb, callcards, smith, louhi), and a planted module with such a call fails the scan; moonscale's _locals, _local and _ask pick through route for the purpose they are given, and regen and foresight name theirs :: python3 plugin/tests/run.py test_purpose_named
step: test_purpose_named with the alias-aware scan, the planted-module case and a stub route for the picker
step: purpose through moonscale's picker and _ask (text when left out), then at the regen and foresight call sites

[h3b] Look-ahead, steers and playbooks name their model jobs
type: FEATURE
tier: S
files: plugin/lib/sampo/ahead.py, plugin/lib/sampo/steermeter.py, plugin/lib/sampo/playbooks.py, plugin/tests/test_purpose_text_jobs.py
after: h3
covers: 4
criterion: with a complete stub that records each call, every model call in ahead, steermeter and playbooks sends the purpose its job is (text, structured or reasoning) and picks through moonscale's picker or route for it, never a profile whose avoid names it :: python3 plugin/tests/run.py test_purpose_text_jobs
step: test first with stub profiles and a recording complete
step: purpose at each call site

[h3c] Self-checks, hooks and the SWE and terminal benches name their model jobs
type: FEATURE
tier: S
files: plugin/lib/sampo/selfaware.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/bench_swe.py, plugin/lib/sampo/benchtb.py, plugin/tests/test_purpose_hook_jobs.py
after: h3
covers: 4
criterion: with a complete stub that records each call, the selfaware and hooks model calls send their job's purpose and pick through moonscale's picker for it, the SWE and terminal bench runs send code, and none goes to a profile whose avoid names its purpose :: python3 plugin/tests/run.py test_purpose_hook_jobs
step: test first with stub profiles and a recording complete
step: purpose at each call site

[h4] Sampo Code and the exam route by purpose
type: FEATURE
tier: M
files: plugin/lib/sampo/smith.py, plugin/lib/sampo/louhi.py, plugin/tests/test_smith_purpose.py, plugin/tests/test_purpose_named.py
after: h3, h3b, h3c, h6
covers: 4
criterion: a Sampo Code run with no model named acts on route code for the whole run and asks its plan and close notes of route reasoning when no planner is named, never a profile whose avoid names the job; louhi's model calls name theirs; the test_purpose_named allowlist is empty and the scan passes :: python3 plugin/tests/run.py test_smith_purpose test_purpose_named
step: test first with stub profiles
step: purpose at the smith and louhi model call sites, then empty the allowlist

[h5] Calling cards over MCP: any MCP client finds, reads and calls a card by name
type: FEATURE
tier: M
files: plugin/lib/sampo/mcp.py, plugin/tests/test_mcp_cards.py
covers: 3
criterion: sampo mcp lists card_pick, card_show and card_call; card_call runs a fixture card confined with schema-checked inputs and returns its checked text and diff while the worktree stays unchanged, its outcome recorded as a pass, never as refused; where the machine cannot confine it returns that status and never runs unconfined; an unknown name is refused naming the nearest card; a sensitive project serves none :: python3 plugin/tests/run.py test_mcp_cards
step: test first over the stdio protocol with a fixture card root
step: the three tools in the mcp.py table; card_call with a guard that keeps the checked bytes and refuses the write, record off and the outcome recorded as a pass, the diff built from the kept bytes

[h6] Differential verification: a second writer must agree, or the card is provisional
type: FEATURE
tier: M
files: plugin/lib/sampo/carddiff.py, plugin/lib/sampo/callcards.py, plugin/tests/test_carddiff.py
after: h1
covers: 2, 4
criterion: a planted card whose gen.py and check.py share a wrong rule is held provisional by the differential run (stub second writer, the card cases plus schema-generated inputs), an agreeing card stays proven, and pick offers proven cards before provisional ones :: python3 plugin/tests/run.py test_carddiff
criterion: with a complete stub that records each call, the model card step sends purpose structured through route, the bench probe sends text and the second writer sends code :: python3 plugin/tests/run.py test_carddiff
step: test first with a planted slug card and a stub writer
step: carddiff.run(card, writer) keeping provisional.json in the card state; pick reads it to order proven first
step: purpose at the two callcards model calls and the second writer

[h7] Verifier-guided search on any failing check, the default only when measured
type: FEATURE
tier: M
files: plugin/lib/sampo/vsearch.py, plugin/lib/sampo/smith.py, plugin/tests/test_vsearch_trigger.py
after: h4
covers: 5
criterion: with a fake model the search fires on a failing check of a step that has no verify of its own and once half the turn budget passes with no green check; search auto is the local default only when stub paired exam rows show search beating search 1 at p below 0.05 by callcards.sign_test, else it stays off and the run says why :: python3 plugin/tests/run.py test_vsearch_trigger
step: test first with a fake model and stub rows
step: vsearch.should_search and default_on, and the two trigger points in smith

[h8] Card render post-check: a post works card is rendered and gated outside the jail
type: FEATURE
tier: M
files: plugin/lib/sampo/cardrender.py, plugin/lib/sampo/callcards.py, plugin/tests/test_card_render.py
after: h6
covers: 6
criterion: a fixture card whose card.json says post works is applied only after the parent renders its scratch SVGs dark and light through works and the gates pass; a blank or overflowing render is refused naming the gate; no browser leaves status environment, never applied; a card without post is unchanged :: python3 plugin/tests/run.py test_card_render
step: test first with a stub renderer and a fixture card
step: cardrender.post_check and the post hook in callcards._call before _apply

[h8b] The two art cards deliver through the render post-check
type: FEATURE
tier: S
files: plugin/cards/_lib/artkit.py, plugin/cards/art-abstract/card.json, plugin/cards/art-landscape/card.json, plugin/tests/test_card_render.py, plugin/tests/test_art_card_pair.py
after: h8
covers: 6
criterion: art-abstract and art-landscape declare post works; in the jail artkit passes the source gates and leaves the render to the parent; a stub-rendered call of each is applied only after its dark and light renders pass the gates, and the pair's own tests still pass :: python3 plugin/tests/run.py test_card_render test_art_card_pair
step: test first with a stub renderer over both cards
step: artkit's jailed check passes the source gates when post works is declared; post works in the two card.json files

[h9] Carded task kinds: each code card names the yardstick kinds it serves
type: FEATURE
tier: S
files: plugin/cards/failing-frame/card.json, plugin/cards/py-none-guard/card.json, plugin/cards/py-outline/card.json, plugin/cards/py-callers/card.json, plugin/cards/locate-function/card.json, plugin/cards/pick-function/card.json, plugin/lib/sampo/cardgap.py, plugin/tests/test_card_kinds.py
covers: 7
criterion: carded_kinds reads kinds from every loaded card, plugin and admitted store, leaves out a card whose kinds entry is not suite:kind with its reason, and the six code cards each name at least exam:bug :: python3 plugin/tests/run.py test_card_kinds
step: test first over a temp card root
step: cardgap.carded_kinds and a kinds line in the six card.json files

[h10] The cards gap: local with cards beside the Claude row on each carded kind
type: FEATURE
tier: M
files: plugin/lib/sampo/cardgap.py, plugin/lib/sampo/callcards.py, plugin/lib/sampo/cli.py, plugin/tests/test_cardgap.py
after: h8, h9
covers: 7
criterion: from stub card-bench rows, yardstick rows and exam reference lines, gap pairs by suite, project and scenario through yardstick.gap with paired on and reports per carded kind the cards rate beside the Claude rate with n; a Haiku reference line sits on neither side; sampo card gap exits 1 when a kind trails or has under MIN_N pairs and 0 when every carded kind matches :: python3 plugin/tests/run.py test_cardgap
step: test first with fixture rows
step: cardgap.rows and gap, and the gap action in callcards.cmd_card and cli.py

[h10b] Card bench on the reference-graded scenarios, and the cards-gap measure
type: FEATURE
tier: S
files: plugin/lib/sampo/callcards.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/measure.py, plugin/tests/test_cardgap.py
after: h10
covers: 7
criterion: card bench --held runs only the scenarios a Sonnet or Opus reference graded on that run; the cards-gap measure in the measure.py registry reads the number sampo card gap computes and exits 1 past --max or when a carded kind is unmeasured :: python3 plugin/tests/run.py test_cardgap
step: test first with fixture rows and a stub bench runner
step: --held in callcards.bench and cli.py, cards-gap in the measure.py registry

[h11] One page on hands: how any model calls cards and skills, routing and the cards gap
type: FEATURE
tier: S
files: docs/hands.md, plugin/tests/test_hands_doc.py
after: h2b, h5, h10b
covers: 3, 7
criterion: docs/hands.md names each MCP card tool, sampo card call, gap and bench --held, sampo models tag and every models.PURPOSES entry, and the test fails when one of them is missing or a named verb is unknown to the CLI :: python3 plugin/tests/run.py test_hands_doc
step: test first reading the doc and the CLI parser
step: write docs/hands.md task-first, with examples that run
## Integration
criterion: every Hands child test passes together on the merged tree :: python3 plugin/tests/run.py test_purpose_route test_modelcard test_purpose_named test_purpose_text_jobs test_purpose_hook_jobs test_smith_purpose test_mcp_cards test_carddiff test_vsearch_trigger test_card_render test_art_card_pair test_card_kinds test_cardgap test_hands_doc test_callcards
covers: 1
criterion: every configured local profile carries purposes, sampling and avoid from its own model card :: sampo models tag
covers: 4
criterion: on every carded task kind a small local model with the cards passes as often as the Claude row (Sonnet or Opus, never Haiku), on paired scenarios, with at least MIN_N of each :: sampo card gap
covers: 1
## Children
h1 → T-5131  Purpose routing: route(purpose) picks only models made for …  (block c9c7b82d)
h5 → T-5132  Calling cards over MCP: any MCP client finds, reads and cal…  (block 6b3c77fd)
h9 → T-5133  Carded task kinds: each code card names the yardstick kinds…  (block b782c73c)
h2 → T-5134  Model-tags card: a model calling card reads a model card in…  (block d673d1d2)
h3 → T-5135  The purpose scan, and the shared local picker carries the j…  (block 4fb53ee0)
h6 → T-5136  Differential verification: a second writer must agree, or t…  (block 5e969f7c)
h2b → T-5137  Tagging a profile: sampo models tag writes a model card's p…  (block 19ed45ca)
h3b → T-5138  Look-ahead, steers and playbooks name their model jobs  (block e15ab8e1)
h3c → T-5139  Self-checks, hooks and the SWE and terminal benches name th…  (block d29b0395)
h8 → T-5140  Card render post-check: a post works card is rendered and g…  (block 4b51eff5)
h4 → T-5141  Sampo Code and the exam route by purpose  (block b87b69c4)
h8b → T-5142  The two art cards deliver through the render post-check  (block 2b4c73f9)
h10 → T-5143  The cards gap: local with cards beside the Claude row on ea…  (block 2676d08c)
h7 → T-5144  Verifier-guided search on any failing check, the default on…  (block 34aa7336)
h10b → T-5145  Card bench on the reference-graded scenarios, and the cards…  (block ed3f120a)
h11 → T-5146  One page on hands: how any model calls cards and skills, ro…  (block 8d192101)
