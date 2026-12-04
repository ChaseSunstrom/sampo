---
id: T-7322
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/train.py, plugin/tests/test_train_stacked_hold.py]
depends_on: []
source: discovered
created: 2026-11-27T11:18:01Z
updated: 2026-12-01T09:17:23Z
asked: derived
inferred_deps: [T-5731, T-6309, T-6312]
inferred_why: T-5731: named in its request; T-6309: named in its request; T-6312: named in its request
done_in: T-8407
---
# A lane stacked on a blocked lane is held with no end: train._dep_hold says 'joins once T-X has landed' every land even when T-X is blocked with its resumes spent (T-6309/T-6312 on T-5731, 7+ hours); name the blocked base and its reason in the hold, and once a day re-queue the base's recovery (or flag the stack in sampo next) instead of holding silently
## Raw request
> A lane stacked on a blocked lane is held with no end: train._dep_hold says 'joins once T-X has landed' every land even when T-X is blocked with its resumes spent (T-6309/T-6312 on T-5731, 7+ hours); name the blocked base and its reason in the hold, and once a day re-queue the base's recovery (or flag the stack in sampo next) instead of holding silently
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a lane stacked on a blocked base is held with the base's block reason named and the base re-queued — verify with `python3 plugin/tests/run.py test_train_stacked_hold`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test: a stacked lane on a blocked base gets a hold naming the block and the base is put back in the queue; then make _dep_hold do it  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T11:18:01Z created
- 2026-11-29T23:27:40Z batched into T-8407
- 2026-12-01T09:17:23Z done in T-8407 (batch)
## Follow-ups captured
