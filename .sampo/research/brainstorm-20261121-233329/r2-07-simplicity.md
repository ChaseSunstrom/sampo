# Brainstorm — lens: simplicity

- **Put every card behind one `sampo run NAME`** — CLEAN — value 4 — effort M — risk med — category: front door
  Why: the pack lists four overlapping systems (cards, `sampo do` routines, `sampo lib` knowledge cards, skills) and no card call has ever been recorded. Four front doors split the attention a "used" metric needs. Assumption: routines and cards can share one name table without breaking existing callers.
  Done when: `sampo run X` resolves a card, a routine or a lib note from one list, and `sampo card call` and `sampo do` still work as aliases.

- **Fold the 36 authored css/html/json/jsonl audit cards into a handful of parameterized audit cards** — CLEAN — value 3 — effort M — risk low — category: stock pruning
  Why: the pack says the authored cards are "mostly audits: css-*, html-*, json-*, jsonl-*". Dozens of near-identical names crowd out ranking and the offer lists. Assumption: the audits differ mainly by a rule table.
  Done when: the store lists at most 8 audit cards, each taking a `rules=` input, and every old name still resolves to one of them with the same test results.

- **Cut a card to one file** — FEATURE — value 5 — effort M — risk med — category: authoring cost
  Why: a card is now card.json, gen.py or templates, check.py and tests.json. Asking for "a crap ton more" means authoring cost is the bottleneck, and `cardauthor` must write four coordinated files per draft. Assumption: purpose, schema and tests can live in a docstring and a decorator, with the checker as a function in the same file.
  Done when: a single `.py` file passes `sampo card test`, and 3 existing cards are ported with identical bench results.

- **Print the hand-done equivalent with every card result** — FEATURE — value 4 — effort S — risk low — category: fallback
  Why: the Session limit of 3 failures per card means a failed call can leave a model worse off than doing it by hand. Assumption: most py and template cards can name the shell or edit sequence they replace.
  Done when: any `bad_input`, `checker_failed` or `stale` result ends with a one-line "by hand: …" that a local model follows to finish the job.

- **Wild: expose each card as a plain executable `sampo-NAME` on PATH, with no MCP and no hook** — FEATURE — value 5 — effort M — risk med — category: discovery
  Why: Claude Code and local smith already know Bash and tab completion, and the pack says Claude sessions never see cards because `sampo mcp` has none. A binary named for what it does needs no new protocol and no nudge. Wild. Assumption: PATH shims survive the Ward and the guard's exec rules.
  Done when: in a fresh session, `ls $(dirname $(which sampo))` lists the cards and `sampo-py-outline file.py` runs the jailed call.

- **Collapse card kinds from four to two, deterministic and model, and make chain just a list of names** — CLEAN — value 3 — effort M — risk med — category: schema
  Why: py, template, model and chain are four code paths in `callcards.py`, and the 33 SVG drawers are templates in disguise. Fewer kinds make the author, the bench and the doctor simpler. Assumption: template is expressible as a py generator with a string template.
  Done when: `callcards.py` handles two kinds, every card's tests.json still passes, and a chain card reads as a bare list of card names.

- **Set a hard offer budget: at most 3 cards named per surface, and a description of 80 characters or fewer** — FIX — value 4 — effort S — risk low — category: attention
  Why: with 70+ cards and 37 stock names, naming them all in briefs or MCP lists swamps a local model's context. The repo already caps skill listings (the 2600-char Skills test is red). Assumption: the same lint style applies.
  Done when: a docs-style test fails on any card description over 80 characters, and no brief, MCP list or nudge shows more than 3 card names.

- **Name cards by a fixed verb list: outline, find, rename, move, bump, scaffold, fix, explain, audit, summarize** — CLEAN — value 4 — effort S — risk low — category: taxonomy
  Why: 70 free-form names make "which card?" a search problem for every model. A closed verb set turns lookup into `sampo run fix <what>` and gives the "crap ton more" ask a shape. Assumption: nearly all current cards map onto one of ten verbs.
  Done when: `sampo card list --by verb` groups every card under one verb, and `card author` refuses names outside the list.

- **Cluster the 92 card requests into about 15 canonical asks and close the duplicates** — CLEAN — value 3 — effort S — risk low — category: backlog
  Why: 53 of the 92 were proposed by a local writer, so repeats are likely. Drain covers building them, not collapsing them first. Assumption: many of the asks overlap in wording.
  Done when: open requests fall to 20 or fewer, each closed one names its canonical request, and `sampo card rank` misses file against the canonical one.

- **Wild: every passing real call appends itself to the card's tests.json, so use becomes the test suite** — FEATURE — value 4 — effort M — risk med — category: ledger
  Why: no calls.jsonl exists and tests are hand-written. One file would be both the usage record and the regression set, with no separate ledger. Wild. Assumption: inputs and outputs can be redacted to a small fixture.
  Done when: a real call in a session adds one anonymized case to that card's tests.json, and `sampo card test` replays it.

- **Wild: fold card help into the schema, so `sampo run NAME --help` is the only documentation** — FEATURE — value 3 — effort S — risk low — category: docs
  Why: the pack shows cards carrying purpose, examples and an input schema, yet MASTER.md and a gallery are being asked for separately. One generated man-page-style help serves Claude, local models and people. Wild. Assumption: purpose and examples are already filled in for stock cards.
  Done when: `--help` prints purpose, an example call, inputs and the hand equivalent for all stock cards, and a test fails on a card with none.

- **Wild: ship a card-free mode as the default comparison, one flag `cards=off` that also removes the code paths** — CLEAN — value 3 — effort S — risk low — category: A/B
  Why: "exists ≠ used ≠ effective" needs a clean off arm, and the steer says a free arm beating the session arm is a top gap. A single switch makes the card-on versus card-off duel a one-line setting. Wild. Assumption: no other feature depends on cards being loaded.
  Done when: with `cards=off`, no card text appears in any brief or MCP list, and the same task runs both ways from one command.

- **Split SVG art drawers into their own `art` namespace outside the card list** — CLEAN — value 3 — effort S — risk low — category: stock pruning
  Why: about 33 of the 37 stock cards are panel-* and art-* drawers, so the card count says "37" while only 4 are code readers. Assumption: the Board and docs only reach them by exact name.
  Done when: `sampo card list` shows only work cards, `sampo art list` shows the drawers, and the Board panels render unchanged.

Next question: Which single card, if it saved one turn per session, would raise the use rate enough to prove the whole layer, and can that be measured with no new tooling?
Next question: What would be left to delete in the card system if the front door, the verbs and the one-file format all shipped?
