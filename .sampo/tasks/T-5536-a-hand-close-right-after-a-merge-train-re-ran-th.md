---
id: T-5536
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T03:27:53Z
updated: 2026-11-30T03:08:38Z
done_in: T-6638
---
# A hand close right after a merge train re-ran the whole affected gate (T-4743,…
## Raw request
> a hand close right after a merge train re-ran the whole affected gate (T-4743, 2026-11-15: close steps 1113 s, 'affected 1097.0 s (ran)') though the train's gate had just passed on that tree and said 'sampo check now reuses this pass while only CHANGELOG.md and the sync mirror change'; find what made the close's tree or world differ from the train's pass (the prove's start-tree run, the lesson/docs writes, the uncommitted CHANGELOG.md) and make the close reuse it
> (a follow-up captured on T-3268)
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
- 2026-11-22T03:27:53Z created
- 2026-11-26T01:49:55Z batched into T-6638
- 2026-11-30T03:08:38Z done in T-6638 (batch)
## Follow-ups captured
