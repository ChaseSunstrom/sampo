---
id: T-6777
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/cards/_lib/artkit.py, plugin/cards/art-abstract/card.json, plugin/cards/art-landscape/card.json, plugin/lib/fmsteward_base.py, plugin/lib/fmsteward_retrain.py, plugin/lib/sampo/callcards.py, plugin/lib/sampo/carddiff.py, plugin/lib/sampo/cardgap.py, plugin/lib/sampo/cardrender.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lake.py, plugin/lib/sampo/measure.py, plugin/lib/sampo/steward.py, plugin/lib/sampo/steward_base.py, plugin/lib/sampo/steward_retrain.py, plugin/tests/test_art_card_pair.py, plugin/tests/test_card_render.py, plugin/tests/test_carddiff.py, plugin/tests/test_cardgap.py, plugin/tests/test_steward_base.py, plugin/tests/test_steward_measure.py, plugin/tests/test_steward_retrain.py]
depends_on: [T-3010, T-3486, T-4314, T-4838, T-4994, T-4995, T-5005, T-5012, T-5120, T-5121, T-5123, T-5126, T-5131, T-5133, T-5204]
source: user
created: 2026-11-26T01:51:12Z
updated: 2026-11-26T01:51:12Z
asked: derived
batch: [T-5124, T-5125, T-5129, T-5136, T-5140, T-5142, T-5143, T-5145]
---
# Batch: Steward shared model: a new project ans…; Steward trains itself at the close: eve…; Steward measures: sampo meas…
## Raw request
> T-5124: Child base of T-4315 (The steward): Steward shared model: a new project answers at once from every project on this machine
> T-5125: Child retrain of T-4315 (The steward): Steward trains itself at the close: every head after K new finished tasks, no clock
> T-5129: Child measure of T-4315 (The steward): Steward measures: sampo measure steward-ms and steward-heldout
> T-5136: Child h6 of T-4316 (Hands): Differential verification: a second writer must agree, or the card is provisional
> T-5140: Child h8 of T-4316 (Hands): Card render post-check: a post works card is rendered and gated outside the jail
> T-5142: Child h8b of T-4316 (Hands): The two art cards deliver through the render post-check
> T-5143: Child h10 of T-4316 (Hands): The cards gap: local with cards beside the Claude row on each carded kind
> T-5145: Child h10b of T-4316 (Hands): Card bench on the reference-graded scenarios, and the cards-gap measure
## Interpretation
Reading 1: do T-5124, T-5125, T-5129, T-5136, T-5140, T-5142, T-5143, T-5145 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6777. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5124: sampo steward train --shared trains each head over the projects lake.projects() keeps into the machine state dir and never a repo; a project with no finished tasks classifies from the shared model, one with history leans on its own rows by share n/(n+K); a sensitive or opted-out project rows never enter the shared weights — verify with `python3 plugin/tests/run.py test_steward_base`
- [ ] T-5125: closing the Kth task (default 20) since the last train starts one detached train of every registered head at nice 19 under a time bound and logs a steward_train ledger event; a close below K costs only a count; sampo steward train trains every head, not only type and tier; a second close during a running train starts none — verify with `python3 plugin/tests/run.py test_steward_retrain`
- [ ] T-5129: sampo measure steward-ms --max 5 exits 1 on planted steward_exam events whose slowest head p50 is 8 ms and 0 at 2 ms, printing ms not minutes; steward-heldout --min reads the lowest head held-out score the same way; both are in MEASURES and accept-to-live still prints minutes — verify with `python3 plugin/tests/run.py test_steward_measure`
- [ ] T-5136: a planted card whose gen.py and check.py share a wrong rule is held provisional by the differential run (stub second writer, the card cases plus schema-generated inputs), an agreeing card stays proven, and pick offers proven cards before provisional ones — verify with `python3 plugin/tests/run.py test_carddiff`
- [ ] T-5136: with a complete stub that records each call, the model card step sends purpose structured through route, the bench probe sends text and the second writer sends code — verify with `python3 plugin/tests/run.py test_carddiff`
- [ ] T-5140: a fixture card whose card.json says post works is applied only after the parent renders its scratch SVGs dark and light through works and the gates pass; a blank or overflowing render is refused naming the gate; no browser leaves status environment, never applied; a card without post is unchanged — verify with `python3 plugin/tests/run.py test_card_render`
- [ ] T-5142: art-abstract and art-landscape declare post works; in the jail artkit passes the source gates and leaves the render to the parent; a stub-rendered call of each is applied only after its dark and light renders pass the gates, and the pair's own tests still pass — verify with `python3 plugin/tests/run.py test_card_render test_art_card_pair`
- [ ] T-5143: from stub card-bench rows, yardstick rows and exam reference lines, gap pairs by suite, project and scenario through yardstick.gap with paired on and reports per carded kind the cards rate beside the Claude rate with n; a Haiku reference line sits on neither side; sampo card gap exits 1 when a kind trails or has under MIN_N pairs and 0 when every carded kind matches — verify with `python3 plugin/tests/run.py test_cardgap`
- [ ] T-5145: card bench --held runs only the scenarios a Sonnet or Opus reference graded on that run; the cards-gap measure in the measure.py registry reads the number sampo card gap computes and exits 1 past --max or when a carded kind is unmeasured — verify with `python3 plugin/tests/run.py test_cardgap`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-5124: plugin/lib/sampo/lake.py: projects(projects=None) returns the kept projects (the sensitive and lake_optout filter collect runs today), and collect uses it, its rows unchanged  <- CURRENT
2. [ ] T-5124: plugin/lib/sampo/steward_base.py: steward_labels.rows over lake.projects() to per-head shared weights, the blend order project then shared then priors, load bounded and cached per process, run(p, args) trains or shows the shared weights
3. [ ] T-5124: plugin/lib/sampo/steward.py: classify blends the shared model between the project model and the priors; train --shared calls steward_base
4. [ ] T-5125: plugin/lib/sampo/steward_retrain.py: train_all(p) over steward.train and each HEADS head, due(p) from the last steward_train event, a lock so one train runs at a time, maybe(p) at the close, run(p, args) shows the count since the last train
5. [ ] T-5125: plugin/lib/sampo/cli.py: the task done path calls steward_retrain.maybe(p) after the close is recorded, never failing the close; plugin/lib/sampo/steward.py cmd_train calls train_all
6. [ ] T-5129: plugin/lib/sampo/measure.py: each MEASURES entry names the ledger kinds it reads and its unit (the unit field T-4314 c3 adds, or added here if it has not landed); read() asks the ledger for those kinds; cmd_measure prints and bounds in the entry unit; two functions over steward_exam events
7. [ ] T-5129: plugin/tests/test_steward_measure.py: planted events over and under each bound, an empty window, the minute measures unchanged
8. [ ] T-5136: test first with a planted slug card and a stub writer
9. [ ] T-5136: carddiff.run(card, writer) keeping provisional.json in the card state; pick reads it to order proven first
10. [ ] T-5136: purpose at the two callcards model calls and the second writer
11. [ ] T-5140: test first with a stub renderer and a fixture card
12. [ ] T-5140: cardrender.post_check and the post hook in callcards._call before _apply
13. [ ] T-5142: test first with a stub renderer over both cards
14. [ ] T-5142: artkit's jailed check passes the source gates when post works is declared; post works in the two card.json files
15. [ ] T-5143: test first with fixture rows
16. [ ] T-5143: cardgap.rows and gap, and the gap action in callcards.cmd_card and cli.py
17. [ ] T-5145: test first with fixture rows and a stub bench runner
18. [ ] T-5145: --held in callcards.bench and cli.py, cards-gap in the measure.py registry
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:12Z created
## Follow-ups captured
