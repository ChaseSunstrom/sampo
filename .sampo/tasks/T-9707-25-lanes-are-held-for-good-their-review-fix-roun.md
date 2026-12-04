---
id: T-9707
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T22:17:13Z
updated: 2026-12-03T18:00:52Z
asked: derived
inferred_deps: [T-3935, T-5379, T-7619]
inferred_why: T-3935: named in its request; T-5379: named in its request; T-7619: named in its request
done_in: T-8545
---
# 25 lanes are held for good: their review fix rounds end with no commit (the fixer says…
## Raw request
> 25 lanes are held for good: their review fix rounds end with no commit (the fixer says it cannot read the task's audit brief and asks for a grant, e.g. T-6841; others stop at 60 turns), the pilot records the outcome as exception, and after 3 tries at one tip _review_ask (train.py ~4600) never asks again. Fixers must get the brief's text in their prompt, a no-commit end must count as a failed fix round, not an exception, and a held lane needs a way out (T-7619, T-5379, T-3935 at pilot_exc_tries 3, code f763ae50c11c)
> (a follow-up captured on T-5955)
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
- 2026-12-01T22:17:13Z created
- 2026-12-03T18:00:52Z done in T-8545
## Follow-ups captured
