---
id: T-7408
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T17:16:15Z
updated: 2026-12-03T17:57:01Z
asked: derived
---
# Art-landscape: draw() says 'looping every {motion}' with no check that its layers move;…
## Raw request
> art-landscape: draw() says 'looping every {motion}' with no check that its layers move; check whether it has the same still-picture alt-text gap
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
- 2026-11-27T17:16:15Z created
- 2026-12-03T17:57:01Z dropped: done on trunk: art-landscape gen.py:62 always draws the animated sun halo (anim pulse) and test_art_card_pair.py:112-116 asserts 'animation:' and the duration in every non-none sample
## Follow-ups captured
