---
id: T-7530
type: FEATURE
tier: L
status: captured
priority: normal
scope: [site]
depends_on: [T-6507]
source: user
created: 2026-11-28T00:20:11Z
updated: 2026-11-29T23:28:01Z
asked: verbatim
batched_in: T-8426
---
# Redo every page of the website (site/: landing, features, cards, tools, genesis,…
## Raw request
> FEATURE: Redo every page of the website (site/: landing, features, cards, tools, genesis, benchmarks, the docs pages build.py renders) in the platform's liquid-glass look: one token set shared with plugin/web/live/board-tokens.json (build.py's tokens_css reads it), layered translucent panels with backdrop blur and specular edges over a deep field, the Sampo logo (site/assets/sampo.svg) in the bar and hero, spring transitions at 60 fps with a prefers-reduced-motion fallback, both themes, phone width, no outside loads. Real data only. #T-6507 @site
> CONTEXT: the user's words (2026-11-27): "redo the entire website to match the modern glass look of the platform that will be built, and update every single doc page and everything to be accurate, and concise, etc. beautiful diagrams, etc." The platform look is T-6507's (plugin/web/live restyle: translucent layered glass, backdrop blur, specular edges, spring motion); its tokens live in plugin/web/live/board-tokens.json.
> MUST: screenshots of every page in dark and light, at desktop and phone width, reviewed before close (ui-self-qa: no empty slots, cut text or overlap)
> MUST: the existing site tests stay green and every page still passes outside_loads and safe_out
> DONE-WHEN: the site builds with the shared tokens and its tests pass :: python3 plugin/tests/run.py test_site
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-28T00:20:11Z created
- 2026-11-28T00:20:18Z set tier=L
- 2026-11-29T23:28:01Z batched into T-8426
## Follow-ups captured
