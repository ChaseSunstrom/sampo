---
id: T-7326
type: CLEAN
tier: S
status: captured
priority: normal
scope: [plugin/lib/sampo/custompanels.py]
depends_on: []
source: discovered
created: 2026-11-27T12:10:56Z
updated: 2026-12-01T03:44:14Z
asked: derived
---
# CLEAN: merge custompanels _clean and _line control-character strippers into one helper…
## Raw request
> CLEAN: merge custompanels _clean and _line control-character strippers into one helper (they differ on tab and newline)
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
- 2026-11-27T12:10:56Z created
## Follow-ups captured
- [ ] FEATURE: - custompanels.py:231 puts the matched private value (`hit[:40]`) into a ValueError the CLI prints. Check that against the never-print rule (test_private_terms.py:25). Separate task (f-809b5af7 discovered)
