---
id: T-6186
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-23T05:09:02Z
updated: 2026-11-28T06:01:28Z
asked: derived
done_in: T-6846
---
# The pilot's 'tip moved during review' exception names the same sha twice when only the lane's worktree changed (uncommitted edits), so the reason reads as a contradiction
## Raw request
> The pilot's 'tip moved during review' exception names the same sha twice when only the lane's worktree changed (uncommitted edits), so the reason reads as a contradiction
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a lane whose tip is unchanged but whose worktree changed during review says 'its worktree changed during review (uncommitted edits at <tip>)', and a moved tip still names both shas — verify with `python3 plugin/tests/run.py test_lanepilot -k TipMovedWords`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: TipMovedWords red on trunk; lanepilot.py ~1258 words the two cases apart from _state's tuple  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-23T05:09:02Z created
- 2026-11-26T01:51:49Z batched into T-6846
- 2026-11-28T03:10:48Z steer: widen past the wording. 14 of the 20 'tip moved during review' refusals in pilot-sweep.log have the same tip, so only core.worktree_id moved while the reviewers read, and each threw away a paid review (T-7478 and T-3971 after paid fix rounds). The T-6626/T-7478 lane holds uncommitted tracked edits made at 17:24 local, an hour after its round-1 fix commit at 16:09. Find the writer: a fix session or its child outliving its round, or a refused round's edits left in the tree. Fix it: a refused or timed-out fix round's edits are reset or committed before the next review; a lane that is dirty when a review starts is not reviewed; and the message names the changed paths (git diff --name-only between the two trees). A worktree_tree that returns None on either side (a timeout under load) is rare and is reread, never counted as moved.
- 2026-11-28T03:10:48Z set priority=urgent
- 2026-11-28T06:01:28Z done in T-6846 (batch)
## Follow-ups captured
