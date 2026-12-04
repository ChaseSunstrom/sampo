---
id: T-3716
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-07T20:12:33Z
updated: 2026-11-08T22:07:17Z
group: Ward quote-blind parsing of interpreter code
done_in: T-3713
---
# Ward: an f-string format spec ({dt:.0f}) in python heredoc code is no longer read as a write to a file named .0f
## Raw request
> Ward: an f-string format spec ({dt:.0f}) in python heredoc code is no longer read as a write to a file named .0f
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] python3 - <<'EOF' with import glob, s.replace('Z',''), and print(f'{dt:.0f}s') passes in a project with no brief, while a real open('.0f','w') in the same code is still refused — verify with `python3 plugin/tests/run.py test_guard`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing test in test_guard (the code from the 2026-11-07 refusal, cut down)  <- CURRENT
2. [ ] _quoted_paths: skip string constants inside a FormattedValue's format_spec
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-07T20:12:33Z created
- 2026-11-08T22:07:17Z done in T-3713: landed in 42e77ef47 with T-3713 (fmguard skips FormattedValue format specs; test_guard covers it)
## Follow-ups captured
