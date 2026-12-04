---
id: T-8074
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-29T16:21:38Z
updated: 2026-11-30T04:57:50Z
asked: derived
done_in: T-8309
---
# test_lanepilot.ExceptionLines.test_exception_on_the_cli_is_one_line_and_nonzero is red…
## Raw request
> FIX: test_lanepilot.ExceptionLines.test_exception_on_the_cli_is_one_line_and_nonzero is red at trunk: lane pilot's contract-over exception prints two lines (the exception and an e.g.: sampo lane new hint), the test expects one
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
- 2026-11-29T16:21:38Z created
- 2026-11-29T18:50:02Z folded in from a discovered capture: test_lanepilot.ExceptionLines.test_exception_on_the_cli_is_one_line_and_nonzero red: the CLI error now prints a second ' e.g.: sampo lane new' hint line (seen in T-6343's lane; not touched by its diff) (f-45283249)
- 2026-11-29T23:25:41Z batched into T-8309
- 2026-11-30T04:57:50Z done in T-8309 (batch)
## Follow-ups captured
