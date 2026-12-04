---
id: T-7324
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/blocked.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/fixes.py, plugin/tests/test_blocked_soon.py, plugin/tests/test_blocked_review.py]
depends_on: []
source: discovered
created: 2026-11-27T11:39:25Z
updated: 2026-12-02T13:45:53Z
asked: derived
plan_verify: [python3 -m pytest -q plugin/tests/test_blocked_soon.py plugin/tests/test_blocked_review.py, python3 -m pytest -q plugin/tests/test_lanes.py, python3 plugin/bin/sampo next]
inferred_deps: [T-5731, T-6309, T-6312]
inferred_why: T-5731: named in its request; T-6309: named in its request; T-6312: named in its request
done_in: T-8412
---
# A lane held 'built on X' while X is blocked waits forever and nothing says so (T-6309, T-6312 behind T-5731): name such holds in sampo next and file a FIX for the blocked base
## Raw request
> A lane held 'built on X' while X is blocked waits forever and nothing says so (T-6309, T-6312 behind T-5731): name such holds in sampo next and file a FIX for the blocked base
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo next names a dependent held behind a blocked base — verify with `python3 plugin/tests/run.py test_train -k built_on`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: a held dependent of a blocked base is named with its base's block reason  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T11:39:25Z created
- 2026-11-27T12:29:44Z planning pass: scope plugin/lib/sampo/blocked.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/fixes.py, plugin/tests/test_blocked_soon.py, plugin/tests/test_blocked_review.py
- 2026-11-29T23:27:46Z batched into T-8412
- 2026-11-30T17:55:32Z follow-ups settled: f-c4d6c8a1 dropped
- 2026-12-02T13:45:53Z done in T-8412 (batch)
## Follow-ups captured
- [dropped: filed on its own as T-8970; its root cause is fixed in T-8971] FIX: lanes marked changes_asked by the pilot get no automatic fixer: the mark only relays to sampo next, and the lead is the only reader. 11 finished lanes sat with changes asked and no fixer on 2026-11-30. The runner should launch a fixer for … (f-c4d6c8a1 discovered) — whole text: audits/T-7324.finding-c4d6c8a1.md
