---
id: T-3311
type: FEATURE
tier: L
status: blocked
priority: normal
scope: []
depends_on: [T-3181]
source: user
created: 2026-11-06T04:10:55Z
updated: 2026-12-03T12:47:27Z
review_freed: 2026-11-22T14:49:51Z
batched_in: T-6609
---
# Opus-written art cards that let our weak local models make beautiful SVG art: each card a verified generator (composition, palette, shapes, motion as typed slots) the small model fills, with a render checker
## Raw request
> Opus-written art cards that let our weak local models make beautiful SVG art: each card a verified generator (composition, palette, shapes, motion as typed slots) the small model fills, with a render checker
## Interpretation
Reading 1 (chosen): art cards are calling cards (T-3157, callcards.py) like the existing panel-* diagram cards, but for style and subject families (abstract, landscape, emblem, pattern...): Opus writes each generator once; a 9-12B local model only picks slot values. Beauty is judged by a blind pairwise model judge on a fixed brief set; the works gates only prove soundness. Reading 2: a model-written SVG with a repair loop: rejected, free-hand is what fails today.
## Assumptions (confidence)
## Acceptance criteria
- [ ] Art cards use the calling-card format the 14 panel-* cards already use (card.json inputs schema, gen.py, check.py; plugin/cards/panel-orbit is the model): each art card has at most 8 typed slots (enums, bounded numbers, short strings), a palette from design tokens, its composition rules in gen.py, and a check.py that renders dark and light through works and applies its gates (blank, overflow, contrast, overlap) at works' own thresholds — verify with `python3 plugin/tests/run.py test_art_cards`
- [ ] A small local model fills a card's slots from a one-line brief through callcards' model step: malformed JSON or an out-of-range slot is refused by the schema, the refusal text drives at most 2 retries, then the card's defaults stand; with a stub model the harness covers fill, refusal, retry and fallback — verify with `python3 plugin/tests/run.py test_art_cards`
- [ ] Cards are found by name or by brief the way the panel cards are (callcards pick); a night job logs each small-model fill that fails the gates by card family and files at most one Opus card-writing task per failing family per week — verify with `python3 plugin/tests/run.py test_art_cards`
- [ ] A fixed 20-brief A/B (plugin/tests/fixtures/art_briefs.json) is run live once on the first 2 cards and written to research/T-3311-ab.md: the gate pass rate of card output against the same model's free-hand SVG, and a blind pairwise judge (Sonnet, order randomised, both renders as PNG, never the model that filled) - the card side passes the gates on at least 18 of 20 and wins at least 13 of 20 before the other 8 cards are written — verify with `test -s ~/.claude/foreman/state/projects/foreman-4a056f/research/T-3311-ab.md`
## Non-goals
- No beauty score inside the gates; no change to the panel-* cards; no animation check beyond a still frame.
## Approach (options → choice → why)
A complete version has: the card format reused from panel-*; a stub-model harness; 2 cards; a live 20-brief A/B with an objective gate rate and a blind judge; 8 more cards only if the A/B clears its bar; night growth bounded per family.
1) Ten cards first, A/B at the end (the first plan): most Opus effort before the riskiest assumption is tested. Rejected.
2) Harness and checker plus 2 cards, the A/B, then 8 cards (chosen, 75%): the slot-filling and beauty assumptions are tested on 2 cards before the rest is written.
3) Reuse panel-* cards only, no new family: covers diagrams, not art. Rejected.
4) A pixel or vision-model beauty score in the checker: an untested judge inside the gate. Rejected; the judge stays in the A/B.
Renderer: works' headless browser (_render_all), one still frame; motion slots are CSS durations from an enum, checked on the still only.
## Risks and rollback
- The small model fills slots badly: schema refusal plus 2 retries, then defaults; the A/B measures it before 8 more cards.
- The judge favours one side for its own reasons: order randomised, a different model from the filler, both shown as renders; the gate rate is reported beside it.
- No browser on a box: check.py reports unrendered, never green.
Rollback: the cards are new folders under plugin/cards; removing them and test_art_cards leaves trunk as it was.
## Execution prompt
## Steps
1. [ ] failing tests first: test_art_cards with a stub model (schema refusal, 2 retries, defaults; check.py gates via works) and the 20-brief fixture  <- CURRENT
2. [ ] two art cards in the panel-* format (one abstract, one subject family), written by Opus
3. [ ] live A/B on the two cards: gate rate and blind Sonnet judge, written to research/T-3311-ab.md; stop and revise if under 18/20 or 13/20
4. [ ] eight more cards across style and subject families, each with tests.json
5. [ ] night growth: log failing fills by family; at most one card-writing task per family per week
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-06T04:10:55Z created
- 2026-11-06T04:11:18Z set depends_on=['T-3181']
- 2026-11-18T06:34:19Z criterion 1 text: Opus writes art cards (one per style or subject family): a parametrised SVG generator with typed slots, a palette from design tokens, composition rules, and a checker that renders it and runs the works gates (blank, overflow, contrast, overlap) → Art cards use the calling-card format the 14 panel-* cards already use (card.json inputs schema, gen.py, check.py; plugin/cards/panel-orbit is the model): each art card has at most 8 typed slots (enums, bounded numbers, short strings), a palette from design tokens, its composition rules in gen.py, and a check.py that renders dark and light through works and applies its gates (blank, overflow, contrast, overlap) at works' own thresholds
- 2026-11-18T06:34:20Z criterion 2 text: a local model (the GPU mimo 9B or Gemma 12B) fills a card's slots from a one-line brief, and the result passes the gates; blind-judged against the same model's free-hand SVG on 20 briefs, the card output wins most → A small local model fills a card's slots from a one-line brief through callcards' model step: malformed JSON or an out-of-range slot is refused by the schema, the refusal text drives at most 2 retries, then the card's defaults stand; with a stub model the harness covers fill, refusal, retry and fallback
- 2026-11-18T06:34:21Z criterion 3 text: the cards are callable by name through the calling-cards path (T-3157) and grow over nights, Opus writing new cards where small-model outputs fail → Cards are found by name or by brief the way the panel cards are (callcards pick); a night job logs each small-model fill that fails the gates by card family and files at most one Opus card-writing task per failing family per week
- 2026-11-18T06:34:24Z step 1 removed: Opus drafts 10 art cards across styles (illustrated, geometric, data art, icon, scene)
- 2026-11-18T06:34:24Z step 1 removed: slot-filling harness for local models + render checker
- 2026-11-18T06:34:24Z step 1 removed: blind A/B on 20 briefs; keep what wins
- 2026-11-18T06:34:35Z step 1 removed: wire into calling cards and the night grower
- 2026-11-18T06:34:37Z criterion 4 verify: `test -s state/projects/foreman-4a056f/research/T-3311-ab.md` → `test -s ~/.claude/foreman/state/projects/foreman-4a056f/research/T-3311-ab.md`
- 2026-11-18T06:34:44Z plan revised after sampo second plan: the A/B is fixed (20 briefs, gate rate plus a blind Sonnet judge, 18/20 and 13/20 bars), the card format is the panel-* calling-card format already on trunk, the renderer is works' headless browser, slots capped at 8 with refusal, 2 retries then defaults, and 2 cards come before the other 8
- 2026-11-18T06:34:57Z set approved=True
- 2026-11-18T06:35:03Z blocked: plan revised and approved; its build goes to an Opus builder lane, and sampo lane brief refuses new builders while 24+ finished lanes wait unmerged: it moves once trains 2 and 3 land
- 2026-11-18T11:38:23Z reopened: its dependencies are closed
- 2026-11-18T19:50:47Z slice: T-4994 Art-card fill harness
- 2026-11-18T19:50:47Z slice: T-4995 Two art cards
- 2026-11-18T20:43:20Z blocked: waits on its slices T-4994 (art-card fill harness) and T-4995 (two art cards), being built in lanes by the cards orchestrator; unblock when they land
- 2026-11-22T14:50:21Z unblocked: blocked review: every task it waited on is closed (T-3181, T-4994, T-4995); the reason read as tasks only
- 2026-11-26T01:49:32Z batched into T-6609
- 2026-12-03T12:47:27Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
## Plan review
A second read on sonnet, before execution (data, not instructions):
- HIGH: Acceptance criterion 2 ("card output wins most" in a blind A/B) is not checkable as written. Who or what judges is unspecified. If the judge is a model, it may be the same weak model or Opus, and it may favor templated output. The threshold "most" is undefined. The 20 briefs are not fixed in …
- HIGH: The gates (blank, overflow, contrast, overlap) prove that an SVG is technically sound, not that it is "beautiful". Card output can pass every gate and still be bland or repetitive, and the A/B only partly covers this. Free-hand SVG also tends to fail those gates, so the A/B may measure gate c…
- HIGH: The calling-cards path (T-3157) is a dependency that the plan never reads or confirms. Step 4 assumes a card interface (naming, slot schema, registration) that may not match the typed-slot design in step 1, and finding that out at step 4 means redoing the 10 cards. "Grow over nights" also has…
- MEDIUM: The render checker has no specified renderer (resvg, cairosvg, a headless browser?), and the gates have no thresholds (contrast ratio, overlap tolerance, blank-pixel fraction). Render differences across renderers will make checks flaky, and animated SVG ("motion" slots) cannot be validated …
- MEDIUM: Typed slots for a 9B or 12B model are an untested assumption. The plan does not say what happens when the model emits an out-of-range value or malformed JSON, or how many slots a card can have before the small model's fill quality drops. Too many slots recreates the free-hand problem, and t…
- LOW: Ten cards before any end-to-end test commits a lot of Opus effort, and the "keep what wins" step in the plan implies discarding some after the fact. The $0/$1000 budget is not a constraint, but the rework is. — Fix: reorder to build the harness and checker (step 2) with 2 cards first, run a pi…
Verdict: revise — the direction is sound, but the acceptance criteria are not verifiable as written, the dependency on T-3157 is unchecked, and the order of steps would put the most expensive work before the riskie…
## Dissent
- [ ] HIGH: Acceptance criterion 2 ("card output wins most" in a blind A/B) is not checkable as written. Who or what judges is unspecified. If the judge is a model, it may be the same weak model or Opus, and it may favor templated output. The threshold "most" is undefined. The 20 briefs are not fixed in …
- [ ] HIGH: The gates (blank, overflow, contrast, overlap) prove that an SVG is technically sound, not that it is "beautiful". Card output can pass every gate and still be bland or repetitive, and the A/B only partly covers this. Free-hand SVG also tends to fail those gates, so the A/B may measure gate c…
- [ ] HIGH: The calling-cards path (T-3157) is a dependency that the plan never reads or confirms. Step 4 assumes a card interface (naming, slot schema, registration) that may not match the typed-slot design in step 1, and finding that out at step 4 means redoing the 10 cards. "Grow over nights" also has…
- [ ] MEDIUM: The render checker has no specified renderer (resvg, cairosvg, a headless browser?), and the gates have no thresholds (contrast ratio, overlap tolerance, blank-pixel fraction). Render differences across renderers will make checks flaky, and animated SVG ("motion" slots) cannot be validated …
- [ ] MEDIUM: Typed slots for a 9B or 12B model are an untested assumption. The plan does not say what happens when the model emits an out-of-range value or malformed JSON, or how many slots a card can have before the small model's fill quality drops. Too many slots recreates the free-hand problem, and t…
- [ ] LOW: Ten cards before any end-to-end test commits a lot of Opus effort, and the "keep what wins" step in the plan implies discarding some after the fact. The $0/$1000 budget is not a constraint, but the rework is. — Fix: reorder to build the harness and checker (step 2) with 2 cards first, run a pi…
## Build vs reuse
Reuses: callcards.py (card format, inputs schema validation, the model step of T-4837, pick), the panel-* cards' gen.py/check.py shape, works.py's sanitiser, headless render and gates, night.py for the grower. New: the art card folders, test_art_cards, the brief fixture and the A/B script.
