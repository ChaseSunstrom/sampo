---
id: T-4942
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-18T03:22:02Z
updated: 2026-11-26T01:49:51Z
batched_in: T-6633
---
# fmguard.py:7059` and `_script_verdict` are the single place the guard reads a script.…
## Raw request
> fmguard.py:7059` and `_script_verdict` are the single place the guard reads a script. The new `_run_file_text` should reuse it rather than add a second reader
> (a follow-up captured on T-3288)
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
- 2026-11-18T03:22:02Z created
- 2026-11-26T01:49:51Z batched into T-6633
## Follow-ups captured
