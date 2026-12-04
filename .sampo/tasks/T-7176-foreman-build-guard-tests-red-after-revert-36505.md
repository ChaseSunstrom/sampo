---
id: T-7176
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T06:01:26Z
updated: 2026-11-29T23:27:25Z
asked: derived
inferred_deps: [T-4845]
inferred_why: T-4845: named in its request
batched_in: T-8395
---
# foreman/build guard tests red after revert 36505a812: GuardHeredoc (test_pass4),…
## Raw request
> FIX: foreman/build guard tests red after revert 36505a812: GuardHeredoc (test_pass4), SameAsFm (test_guard_sampo), ScriptPipeShell (test_guard_pipes) — the revert removed the heredoc-to-python guard but its tests still assert it; not from T-4845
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
- 2026-11-27T06:01:26Z created
- 2026-11-29T23:27:25Z batched into T-8395
## Follow-ups captured
