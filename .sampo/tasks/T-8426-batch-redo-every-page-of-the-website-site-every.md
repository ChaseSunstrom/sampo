---
id: T-8426
type: FEATURE
tier: L
status: blocked
priority: normal
scope: [INSTALL.md, README.md, SAMPO.md, docs, site]
depends_on: [T-6507]
source: user
created: 2026-11-29T23:28:01Z
updated: 2026-12-03T12:52:01Z
asked: derived
batch: [T-7530, T-7531, T-7899]
inferred_deps: [T-3300]
inferred_why: T-3300: named in its request
---
# Batch: Redo every page of the website (site/: …; Every doc page accurate and concise, wi…; More UI like the user's reel…
## Raw request
> T-7530: FEATURE: Redo every page of the website (site/: landing, features, cards, tools, genesis, benchmarks, the docs pages build.py renders) in the platform's liquid-glass look: one token set shared with plugin/web/live/board-tokens.json (build.py's tokens_css reads it), layered translucent panels with backdrop blur and specular edges over a deep field, the Sampo logo (site/assets/sampo.svg) in the bar and hero, spring transitions at 60 fps with a prefers-reduced-motion fallback, both themes, phone width, no outside loads. Real data only. #T-6507 @site
> CONTEXT: the user's words (2026-11-27): "redo the entire website to match the modern glass look of the platform that will be built, and update every single doc page and everything to be accurate, and concise, etc. beautiful diagrams, etc." The platform look is T-6507's (plugin/web/live restyle: translucent layered glass, backdrop blur, specular edges, spring motion); its tokens live in plugin/web/live/board-tokens.json.
> MUST: screenshots of every page in dark and light, at desktop and phone width, reviewed before close (ui-self-qa: no empty slots, cut text or overlap)
> MUST: the existing site tests stay green and every page still passes outside_loads and safe_out
> DONE-WHEN: the site builds with the shared tokens and its tests pass :: python3 plugin/tests/run.py test_site
> T-7531: FEATURE: Every doc page accurate and concise, with board-panel diagrams: README.md, INSTALL.md, SAMPO.md, docs/ and the site's docs pages each say only true, current things in fewer words (Sampo today is the runner and the pilot: headless builders, a review pilot, live landing), and each carries the diagrams a reader needs, drawn by sampo panels from a spec planned from the repo (architecture, the lane flow, the cost split), dark and light. Folds in what T-3300's audit still lists. @README.md @INSTALL.md @SAMPO.md @docs @site
> CONTEXT: the user's words (2026-11-27): "redo the entire website to match the modern glass look of the platform that will be built, and update every single doc page and everything to be accurate, and concise, etc. beautiful diagrams, etc." The platform look is T-6507's (plugin/web/live restyle: translucent layered glass, backdrop blur, specular edges, spring motion); its tokens live in plugin/web/live/board-tokens.json.
> MUST: every command shown runs, every number is read from data at build, every diagram names only real parts (sampo readme check passes)
> DONE-WHEN: the docs checks pass :: python3 plugin/tests/run.py test_docs test_site
> T-7899: FEATURE: more UI like the user's reel. User's words: 'And more UI like this: https://www.instagram.com/reel/DeM4Xlhhkgu/?avpt=MXRkeDl0ZTVsam1qag=='. The reel (a web designer's post) is about hero sections, modern website design, visual elements and conversions. Default target: Sampo's user-facing pages (the programmes/live page, the site and README) get hero sections and modern web-design treatment; alternative reading: the Parlor TV app.
## Interpretation
Reading 1: do T-7530, T-7531, T-7899 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8426. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7530: the site builds with the shared tokens and its tests pass — verify with `python3 plugin/tests/run.py test_site`
- [ ] T-7531: the docs checks pass — verify with `python3 plugin/tests/run.py test_docs test_site`
- [ ] T-7899: More UI like the user's reel. User's words: 'And more UI like this:… works
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-7530: Redo every page of the website (site/: landing, features, cards, tools, genesis,…  <- CURRENT
2. [ ] T-7531: Every doc page accurate and concise, with board-panel diagrams: README.md, INSTALL.md,…
3. [ ] T-7899: More UI like the user's reel. User's words: 'And more UI like this:…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:28:01Z created
- 2026-12-03T12:52:01Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
