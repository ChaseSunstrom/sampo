---
id: T-8192
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/tests/test_bench_family.py]
depends_on: []
source: discovered
created: 2026-11-29T19:40:09Z
updated: 2026-11-30T19:40:49Z
asked: derived
done_in: T-8269
---
# FIX: find why test_bench_family.Versions and the test_exam LeanKindGate* classes go red…
## Raw request
> FIX: find why test_bench_family.Versions and the test_exam LeanKindGate* classes go red on the bare base (a date or old-output flake, T-5413): reproduce on a5f7e2086 in a worktree, then fix the cause, not the base-red rule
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
- 2026-11-29T19:40:09Z created
- 2026-11-29T23:24:56Z batched into T-8269
- 2026-11-30T19:21:51Z dropped: duplicate of T-5413: the same base red (Versions, LeanKindGate*) and the fix (train red classifier, cooldown, base-red shape) sits on foreman/T-6681. Not reproducible on a5f7e2086 now: Versions OK, LeanKindGate 7/7 OK
- 2026-11-30T19:40:49Z done in T-8269 (batch)
## Follow-ups captured
