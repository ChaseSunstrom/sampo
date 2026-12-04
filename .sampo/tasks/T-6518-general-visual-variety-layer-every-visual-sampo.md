---
id: T-6518
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-25T19:41:43Z
updated: 2026-12-04T00:55:03Z
asked: verbatim
rival_at: 2026-12-03T19:06:26Z
rival_split: true
builder: 2026-12-04T00:55:03Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
---
# General visual-variety layer: every visual Sampo makes (pages, decks, icons,…
## Raw request
> General visual-variety layer: every visual Sampo makes (pages, decks, icons, illustrations, charts, diagrams, logos, README art) draws from the shared style-pack + art engine + judge, with a no-repeat memory of recent picks per repo so outputs never look alike. Part of T-6509
## Interpretation
Reading 1 (chosen): the library exists (variety.py, T-8860: pick, remember, recent, writer, judge); what T-6518 still asks is that every picture Sampo makes goes through it with a per-repo no-repeat memory, so wire the two shared card entry points (artkit.art_main for art cards, panelkit.card_main for the 32 panel cards) and the card runner, and fold in the open T-8861 review findings on variety.py and art-abstract. Reading 2 (ruled out): build a second variety layer for pages, decks and README art in plugin/lib; ruled out because the cards are the only code that draws pictures here, and the page, deck and logo producers are model-written (no generator to wire), so they are captured as follow-ups, not built tonight. Reading 3 (ruled out): re-do the library; it is done and merged.
## Assumptions (confidence)
## Acceptance criteria
- [ ] remember and recent are safe at the edges: recent(path, 0) is empty, a record appended after a ring with no final newline stays a whole line, a whitespace-only subject picks without raising, and a trim keeps lines another writer appended (lock or append-only rewrite) — verify with `python3 plugin/tests/run.py test_visual_variety -k VarietyEdgesFollowUp`
- [ ] a producer call helper choose(root, subject) reads the repo's memory, picks avoiding it, remembers the pick, and two calls for one subject in one repo draw different picks while a repo with no memory still draws what pick(subject) draws — verify with `python3 plugin/tests/run.py test_visual_variety -k ProducerWiring`
- [ ] the card runner passes the repo's recent picks to a card whose card.json sets the picture flag and keys its cache on them, so the second call for the same inputs in one repo draws another picture, and a card without the flag is unchanged — verify with `python3 plugin/tests/run.py test_visual_variety -k RunnerPassesRecent`
- [ ] art_main and card_main use the passed recent picks, so art-abstract (engine), art-landscape and the panel cards draw another kind or style on the second run and still pass their own check.py — verify with `python3 plugin/tests/run.py test_visual_variety -k CardsAvoidRecent`
- [ ] docs/capabilities.md and docs/map/files-lib-2.md say which producers go through the layer and name the ones that do not (model-written pages, decks, logos) — verify with `grep -qi 'no-repeat' docs/capabilities.md && grep -q 'variety' docs/map/files-lib-2.md && python3 plugin/tests/run.py test_visual_variety -k VarietyDocsNameProducers`
## Non-goals
## Approach (options → choice → why)
Option 1: the card runner (callcards, outside the card jail) reads variety.recent(memory_path(root)) and sends it to a card that opts in with a picture flag in card.json, as a payload field beside inputs; art_main and card_main use it to choose kind and style through variety.pick, and the runner calls variety.remember after a clean call; likely outcome: every picture card varies per repo and the jail stays closed (the card never touches the repo). Option 2: use-what-exists: call remember and recent straight from gen.py with the repo path; likely outcome: fails in the jail (reads only the scratch dir) and breaks the card cache. Option 3: do-less: wire art-abstract only; fails if the criterion says every picture card (panel cards stay alike). Option 4: a new memory service or database; fails because the JSON-lines ring already exists and is symlink-safe. Choice 1 (70%): it keeps the jail, reuses the ring, and two shared entry points cover 34 cards with one change each; the cache key must include the recent window or a cached call would return the same picture twice, so the test pins that.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] red: write VarietyEdgesFollowUp, ProducerWiring, RunnerPassesRecent, CardsAvoidRecent and VarietyDocsNameProducers in plugin/tests/test_visual_variety.py first and watch each fail  <- CURRENT
2. [ ] variety.py: the T-8861 edge fixes (n=0, a missing final newline, whitespace-only subject, no lost append on trim) and choose(root, subject)
3. [ ] callcards.py: pass recent to a card with the picture flag, key the cache on it, remember the pick after a clean call; set the flag in art-abstract, art-landscape and the panel cards' card.json
4. [ ] artkit.art_main and panelkit.card_main: read the passed recent picks and pick through variety.pick; art-abstract engine drops its own pick call for it
5. [ ] docs: capabilities.md and files-lib-2.md name the covered producers and the model-written ones left out; CHANGELOG line; close T-8861 as covered; capture follow-ups for the model-written page, deck and logo producers
6. [ ] run the card checks (python3 plugin/tests/run.py test_art_engine and the panel card tests) and the full gate once at close
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_visual_variety -k VarietyEdgesFollowUp` → ✗ exit 1 · run.py: no test matches test_visual_variety with -k VarietyEdgesFollowUp [ran] [world c30dcdb9a4] (2026-12-03T19:06:54Z)
- (ac 2) `python3 plugin/tests/run.py test_visual_variety -k ProducerWiring` → ✗ exit 1 · run.py: no test matches test_visual_variety with -k ProducerWiring [ran] [world c30dcdb9a4] (2026-12-03T19:06:54Z)
- (ac 3) `python3 plugin/tests/run.py test_visual_variety -k RunnerPassesRecent` → ✗ exit 1 · run.py: no test matches test_visual_variety with -k RunnerPassesRecent [ran] [world c30dcdb9a4] (2026-12-03T19:06:54Z)
- (ac 4) `python3 plugin/tests/run.py test_visual_variety -k CardsAvoidRecent` → ✗ exit 1 · run.py: no test matches test_visual_variety with -k CardsAvoidRecent [ran] [world c30dcdb9a4] (2026-12-03T19:06:54Z)
- (ac 5) `grep -qi 'no-repeat' docs/capabilities.md && grep -q 'variety' docs/map/files-lib-2.md && python3 plugin/tests/run.py test_visual_variety -k VarietyDocsNameProducers` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-03T19:06:54Z)
- (ac 1) `python3 plugin/tests/run.py test_visual_variety -k VarietyEdgesFollowUp` → ✗ exit 1 · run.py: no test matches test_visual_variety with -k VarietyEdgesFollowUp [ran] [world c30dcdb9a4] (2026-12-04T00:46:32Z)
- (ac 2) `python3 plugin/tests/run.py test_visual_variety -k ProducerWiring` → ✗ exit 1 · run.py: no test matches test_visual_variety with -k ProducerWiring [ran] [world c30dcdb9a4] (2026-12-04T00:46:32Z)
- (ac 3) `python3 plugin/tests/run.py test_visual_variety -k RunnerPassesRecent` → ✗ exit 1 · run.py: no test matches test_visual_variety with -k RunnerPassesRecent [ran] [world c30dcdb9a4] (2026-12-04T00:46:32Z)
- (ac 4) `python3 plugin/tests/run.py test_visual_variety -k CardsAvoidRecent` → ✗ exit 1 · run.py: no test matches test_visual_variety with -k CardsAvoidRecent [ran] [world c30dcdb9a4] (2026-12-04T00:46:32Z)
- (ac 5) `grep -qi 'no-repeat' docs/capabilities.md && grep -q 'variety' docs/map/files-lib-2.md && python3 plugin/tests/run.py test_visual_variety -k VarietyDocsNameProducers` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-04T00:46:32Z)
- (ac 1) `python3 plugin/tests/run.py test_visual_variety -k VarietyEdgesFollowUp` → ✗ exit 1 · run.py: no test matches test_visual_variety with -k VarietyEdgesFollowUp [ran] [world c30dcdb9a4] (2026-12-04T00:54:44Z)
- (ac 2) `python3 plugin/tests/run.py test_visual_variety -k ProducerWiring` → ✗ exit 1 · run.py: no test matches test_visual_variety with -k ProducerWiring [ran] [world c30dcdb9a4] (2026-12-04T00:54:44Z)
- (ac 3) `python3 plugin/tests/run.py test_visual_variety -k RunnerPassesRecent` → ✗ exit 1 · run.py: no test matches test_visual_variety with -k RunnerPassesRecent [ran] [world c30dcdb9a4] (2026-12-04T00:54:44Z)
- (ac 4) `python3 plugin/tests/run.py test_visual_variety -k CardsAvoidRecent` → ✗ exit 1 · run.py: no test matches test_visual_variety with -k CardsAvoidRecent [ran] [world c30dcdb9a4] (2026-12-04T00:54:44Z)
- (ac 5) `grep -qi 'no-repeat' docs/capabilities.md && grep -q 'variety' docs/map/files-lib-2.md && python3 plugin/tests/run.py test_visual_variety -k VarietyDocsNameProducers` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-04T00:54:44Z)
## Log
- 2026-11-25T19:41:43Z created
- 2026-11-29T23:25:50Z batched into T-8317
- 2026-11-30T14:44:37Z unbatched: T-8317 was dropped
- 2026-12-04T00:55:03Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6518.builder.md
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- A shared visual-variety layer for Sampo-generated artifacts: pages, decks, icons, illustrations, charts, diagrams, logos, and README art must all be produced through a common style-pack, art engine, and judge with per-repo no-repeat memory; turns on `plugin/lib/sampo/core.py` and `plugin/lib/sampo/…
- A new reusable Sampo visual service: a library of style-pack, art-engine, judge, and repo-memory functions used by existing page/deck/icon/chart generators; turns on a new symbol such as `plugin/lib/sampo/visual.py::pick_visual` and `plugin/lib/sampo/cli.py` commands.
- A front-end/site visual theme layer: Sampo UI, design pages, decks, and illustrations get non-repeating themes from a shared style pack, possibly judged by a backend or frontend judge; turns on `mods/sampo-ui/tests/pictures.test.tsx`, `design/sampo/index.html`, and `design/site/12-forge-illustrated…
- A T-6509-scoped docs/art pipeline: only artifacts associated with task T-6509 or research outputs use the shared style-pack/engine/judge; turns on `.sampo/tasks/T-6509`, `.sampo/research/`, and `site/` template generation.
Approaches:
- Add `plugin/lib/sampo/visual.py` with `StylePack`, `ArtEngine`, `Judge`, and `RepoMemory`; make `core.py`/`hooks.py` call `pick_visual()` before writing any page, deck, icon, illustration, chart, diagram, logo, or README artifact.
- Give `RepoMemory` a stable per-repo key and artifact-kind buckets in `.sampo/visual_memory.json`, storing only recent picks; `judge_pick()` blocks or penalizes candidates already in memory and falls back to least-used/least-recent when needed.
- Expose the chosen style through existing render paths: `plugin/templates/web/index.html` and `design/sampo/index.html` consume style tokens, while `plugin/lib/sampo/cli.py` adds `sampo visual pick/judge/reset` for manual and test use.
- Add `plugin/tests/test_visual_no_repeat.py` to assert same-repo recent picks do not repeat, different repos remain independent, and judge output changes the selected style; run it under `python3 -m pytest -q` and `python3 plugin/tests/e2e/roundtrip.py`.
Failure modes:
- Repo identity is ambiguous: `RepoMemory` keyed by cwd, branch, or HEAD instead of a stable repo identifier makes memory reset across worktrees or leak across repos; turns on the key logic in `visual.py::RepoMemory` and `.sampo/visual_memory.json`.
- The layer is bypassed: direct template writes, README/icon/chart generators, or design HTML emit visual artifacts without `pick_visual()`; turns on a single emit/commit hook in `plugin/lib/sampo/hooks.py` or `core.py` instead of per-template edits.
- Judge is style-blind to memory: it scores aesthetics but not similarity to recent repo picks, so repeated palettes, icon sets, illustration idioms, or chart styles pass; turns on `judge_pick()` comparison against `RepoMemory`.
- No-repeat memory stalls or drifts: an unbounded or too-small recent-pick set can leave no valid style, causing failure, timeout, or silent repetition; turns on bounded `RepoMemory`, least-used fallback, and pick logging in `.sampo/tasks/T-6509`.
## Dissent
- [x] rival reading: A shared visual-variety layer for Sampo-generated artifacts: pages, decks, icons, illustrations, charts, diagrams, logos, and README art must all be produced through a common style-pack, art engine, and judge with per-repo no-repeat memory; turns on `plugin/lib/sampo/core.py` and `plugin/lib/sampo/… — answered: rejected: the layer already exists as plugin/cards/_lib/variety.py with a per-repo JSON-lines memory (T-8860, merged); a second service in core.py or cli.py would duplicate it, and the only code that…
- [x] rival reading: A new reusable Sampo visual service: a library of style-pack, art-engine, judge, and repo-memory functions used by existing page/deck/icon/chart generators; turns on a new symbol such as `plugin/lib/sampo/visual.py::pick_visual` and `plugin/lib/sampo/cli.py` commands. — answered: rejected: the layer already exists as plugin/cards/_lib/variety.py with a per-repo JSON-lines memory (T-8860, merged); a second service in core.py or cli.py would duplicate it, and the only code that…
- [x] rival reading: A front-end/site visual theme layer: Sampo UI, design pages, decks, and illustrations get non-repeating themes from a shared style pack, possibly judged by a backend or frontend judge; turns on `mods/sampo-ui/tests/pictures.test.tsx`, `design/sampo/index.html`, and `design/site/12-forge-illustrated… — answered: rejected: the site, UI and T-6509-only readings are narrower than the request (every visual Sampo makes); the model-written page, deck and logo producers have no generator to wire and are captured as…
- [x] rival reading: A T-6509-scoped docs/art pipeline: only artifacts associated with task T-6509 or research outputs use the shared style-pack/engine/judge; turns on `.sampo/tasks/T-6509`, `.sampo/research/`, and `site/` template generation. — answered: rejected: the site, UI and T-6509-only readings are narrower than the request (every visual Sampo makes); the model-written page, deck and logo producers have no generator to wire and are captured as…
- [x] rival approach: Add `plugin/lib/sampo/visual.py` with `StylePack`, `ArtEngine`, `Judge`, and `RepoMemory`; make `core.py`/`hooks.py` call `pick_visual()` before writing any page, deck, icon, illustration, chart, diagram, logo, or README artifact. — answered: rejected: the layer already exists as plugin/cards/_lib/variety.py with a per-repo JSON-lines memory (T-8860, merged); a second service in core.py or cli.py would duplicate it, and the only code that…
- [x] rival approach: Give `RepoMemory` a stable per-repo key and artifact-kind buckets in `.sampo/visual_memory.json`, storing only recent picks; `judge_pick()` blocks or penalizes candidates already in memory and falls back to least-used/least-recent when needed. — answered: rejected: the layer already exists as plugin/cards/_lib/variety.py with a per-repo JSON-lines memory (T-8860, merged); a second service in core.py or cli.py would duplicate it, and the only code that…
- [x] rival approach: Expose the chosen style through existing render paths: `plugin/templates/web/index.html` and `design/sampo/index.html` consume style tokens, while `plugin/lib/sampo/cli.py` adds `sampo visual pick/judge/reset` for manual and test use. — answered: rejected: the layer already exists as plugin/cards/_lib/variety.py with a per-repo JSON-lines memory (T-8860, merged); a second service in core.py or cli.py would duplicate it, and the only code that…
- [x] rival approach: Add `plugin/tests/test_visual_no_repeat.py` to assert same-repo recent picks do not repeat, different repos remain independent, and judge output changes the selected style; run it under `python3 -m pytest -q` and `python3 plugin/tests/e2e/roundtrip.py`. — answered: rejected: the layer already exists as plugin/cards/_lib/variety.py with a per-repo JSON-lines memory (T-8860, merged); a second service in core.py or cli.py would duplicate it, and the only code that…
