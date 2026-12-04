---
id: T-7562
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot.py]
depends_on: []
source: discovered
created: 2026-11-28T03:10:49Z
updated: 2026-12-02T13:45:53Z
asked: derived
done_in: T-8412
---
# FIX: the pilot throws away paid fix rounds for lane scratch and bytecode: 22 fix…
## Raw request
> FIX: the pilot throws away paid fix rounds for lane scratch and bytecode: 22 fix sessions in pilot-sweep.log ended 'the fix session left/edited a git-
> 
> Attached: /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/ignored-capture.txt
> FIX: the pilot throws away paid fix rounds for lane scratch and bytecode: 22 fix sessions in pilot-sweep.log ended 'the fix session left/edited a git-ignored file' (ANDON.md 12, .fm-scratch/ 7, __pycache__ 3; lanepilot.py ~1695). ANDON.md and .fm-scratch/ are core.SCRATCH_EXCLUDES (core.py:7835), S…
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
- 2026-11-28T03:10:49Z created
- 2026-11-29T23:27:46Z batched into T-8412
- 2026-12-02T13:45:53Z done in T-8412 (batch)
## Follow-ups captured
