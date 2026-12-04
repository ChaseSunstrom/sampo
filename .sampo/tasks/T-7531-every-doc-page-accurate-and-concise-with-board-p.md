---
id: T-7531
type: FEATURE
tier: L
status: captured
priority: normal
scope: [README.md, INSTALL.md, SAMPO.md, docs, site]
depends_on: [T-7530]
source: user
created: 2026-11-28T00:20:11Z
updated: 2026-11-29T23:28:01Z
asked: verbatim
inferred_deps: [T-3300]
inferred_why: T-3300: named in its request
batched_in: T-8426
---
# Every doc page accurate and concise, with board-panel diagrams: README.md, INSTALL.md,…
## Raw request
> FEATURE: Every doc page accurate and concise, with board-panel diagrams: README.md, INSTALL.md, SAMPO.md, docs/ and the site's docs pages each say only true, current things in fewer words (Sampo today is the runner and the pilot: headless builders, a review pilot, live landing), and each carries the diagrams a reader needs, drawn by sampo panels from a spec planned from the repo (architecture, the lane flow, the cost split), dark and light. Folds in what T-3300's audit still lists. @README.md @INSTALL.md @SAMPO.md @docs @site
> CONTEXT: the user's words (2026-11-27): "redo the entire website to match the modern glass look of the platform that will be built, and update every single doc page and everything to be accurate, and concise, etc. beautiful diagrams, etc." The platform look is T-6507's (plugin/web/live restyle: translucent layered glass, backdrop blur, specular edges, spring motion); its tokens live in plugin/web/live/board-tokens.json.
> MUST: every command shown runs, every number is read from data at build, every diagram names only real parts (sampo readme check passes)
> DONE-WHEN: the docs checks pass :: python3 plugin/tests/run.py test_docs test_site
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
- 2026-11-28T00:20:19Z set depends_on=['T-7530']
- 2026-11-29T23:28:01Z batched into T-8426
## Follow-ups captured
- [ ] FEATURE: FEATURE: the Claude Code still (docs/assets/screens/claude-code.png) is written by a command with a shots-style record, not cut by hand from demo/live.mp4 (T-6692 follow-up to T-4006) (f-96750f56 discovered)
